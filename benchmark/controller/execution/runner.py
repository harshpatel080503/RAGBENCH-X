"""
RAGBench-X: Benchmark Experiment Execution Runner
Orchestrates matrix expansion, execution lifecycle, evaluation, and storage persistence.
"""

from __future__ import annotations
import asyncio
import time
from typing import Any, Callable, Dict, List, Optional
from pathlib import Path
import re

from benchmark.adapters.base import BaseAdapter
from benchmark.adapters.native.native_rag import NativeRAGAdapter
from benchmark.controller.lifecycle.state import LifecycleManager, RunState
from benchmark.controller.manifests.config import ExperimentConfig
from benchmark.controller.manifests.provenance import ProvenanceCollector
from benchmark.controller.scheduling.scheduler import ConcurrencyScheduler
from benchmark.core.contracts.request import (
    BenchmarkRequest,
    EvaluatorMetadata,
    GenerationConfig,
    RetrievalConfig,
    TaskType,
)
from benchmark.core.contracts.response import BenchmarkResponse, ResponseStatus
from benchmark.core.contracts.telemetry import RunManifest
from benchmark.core.evaluation.retrieval_eval import RetrievalEvaluator
from benchmark.core.retrieval.chunker import DocumentChunker
from benchmark.core.retrieval.retriever import SharedRetriever
from benchmark.core.retrieval.vector_store import VectorStore
from benchmark.serving.clients.base import BaseInferenceClient
from benchmark.serving.clients.mock_client import MockInferenceClient
from benchmark.serving.clients.openai_client import OpenAIInferenceClient
from benchmark.storage.metadata.db import MetadataStore
from benchmark.workloads.datasets.hotpot_loader import HotpotQALoader, BenchmarkQuestion


class ExperimentRunner:
    """Full-stack benchmark runner executing configuration matrices."""

    def __init__(self, config: ExperimentConfig, metadata_store: Optional[MetadataStore] = None):
        self.config = config
        self.store = metadata_store or MetadataStore()
        self.active_scheduler: Optional[ConcurrencyScheduler] = None

    def cancel_active_run(self) -> None:
        """Cancels currently running benchmark schedule."""
        if self.active_scheduler:
            self.active_scheduler.cancel()

    async def run_experiment(
        self,
        on_run_progress: Optional[Callable[[str, int, int, BenchmarkResponse], None]] = None,
    ) -> List[RunManifest]:
        """
        Executes the entire experiment matrix across frameworks, models, depths,
        concurrencies, and repetitions.
        """
        # 1. Register Experiment in Metadata Store
        config_hash = self.config.compute_config_hash()
        self.store.register_experiment(
            experiment_id=self.config.experiment_id,
            name=self.config.name,
            track=self.config.track,
            description=self.config.description,
            config_hash=config_hash,
            config_data=self.config.model_dump(),
        )

        # 2. Prepare Questions and Corpus
        questions = HotpotQALoader.load_or_create_pilot()
        # Restrict to configured sample_size
        questions = questions[:min(self.config.workload.sample_size, len(questions))]

        corpus_docs = HotpotQALoader.create_corpus_documents(questions)
        chunker = DocumentChunker(target_chunk_size=100)
        chunks = chunker.chunk_documents(corpus_docs)
        corpus_hash = DocumentChunker.compute_corpus_hash(chunks)

        # 3. Build Shared Vector Store
        vector_store = VectorStore(index_name=f"{self.config.experiment_id}_idx")
        index_hash = vector_store.build_index(chunks)
        shared_retriever = SharedRetriever(vector_store)

        completed_manifests: List[RunManifest] = []

        # 4. Matrix Iteration
        matrix = self.config.matrix
        for framework in matrix.frameworks:
            for model in matrix.models:
                for depth in matrix.retrieval_depths:
                    for concurrency in matrix.concurrency_levels:
                        for rep in range(1, matrix.repetitions + 1):
                            run_id = f"{self.config.experiment_id}_{framework}_{model}_k{depth}_c{concurrency}_r{rep}"
                            
                            # Initialize lifecycle
                            lifecycle = LifecycleManager(run_id)
                            lifecycle.transition_to(RunState.VALIDATED)
                            lifecycle.transition_to(RunState.QUEUED)

                            total_reqs = len(questions)
                            self.store.register_run(
                                run_id=run_id,
                                experiment_id=self.config.experiment_id,
                                framework=framework,
                                model=model,
                                dataset=self.config.workload.dataset_name,
                                retrieval_depth=depth,
                                concurrency=concurrency,
                                repetition_index=rep,
                                status=RunState.QUEUED.value,
                                total_requests=total_reqs,
                            )

                            lifecycle.transition_to(RunState.PREPARING)

                            # Select inference client
                            inference_client: BaseInferenceClient
                            if self.config.serving_engine == "mock" or "mock" in model:
                                inference_client = MockInferenceClient()
                            else:
                                inference_client = OpenAIInferenceClient(
                                    endpoint_url=self.config.serving_endpoint,
                                    model_name=model,
                                )

                            # Instantiate framework adapter
                            adapter: BaseAdapter
                            if framework == "native":
                                adapter = NativeRAGAdapter(retriever=shared_retriever, inference_client=inference_client)
                            else:
                                # Fallback or extended adapter
                                adapter = NativeRAGAdapter(retriever=shared_retriever, inference_client=inference_client)

                            # Build requests
                            requests = []
                            for q in questions:
                                req = BenchmarkRequest(
                                    run_id=run_id,
                                    experiment_id=self.config.experiment_id,
                                    question_id=q.question_id,
                                    question_text=q.question_text,
                                    task_type=q.task_type,
                                    framework_name=framework,
                                    model_identifier=model,
                                    dataset_identifier=self.config.workload.dataset_name,
                                    retrieval_configuration=RetrievalConfig(top_k=depth),
                                    generation_configuration=self.config.generation_defaults,
                                    evaluator_metadata=EvaluatorMetadata(
                                        reference_answers=q.reference_answers,
                                        gold_supporting_chunk_ids=[],
                                        gold_supporting_doc_ids=q.gold_supporting_titles,
                                    ),
                                )
                                requests.append(req)

                            # Start Run
                            lifecycle.transition_to(RunState.RUNNING)
                            start_time = time.time()
                            self.store.update_run_status(run_id=run_id, status=RunState.RUNNING.value, start_time=start_time)

                            scheduler = ConcurrencyScheduler(
                                concurrency_limit=concurrency,
                                random_seed=self.config.workload.random_seed + rep,
                            )
                            self.active_scheduler = scheduler

                            def progress_wrapper(done: int, total: int, resp: BenchmarkResponse):
                                if on_run_progress:
                                    on_run_progress(run_id, done, total, resp)

                            responses = await scheduler.execute_workload(
                                requests=requests,
                                adapter_fn=adapter.run,
                                warmup_count=matrix.warmup_requests,
                                on_progress=progress_wrapper,
                            )

                            end_time = time.time()
                            lifecycle.transition_to(RunState.EVALUATING)

                            # Evaluate QA & IR metrics
                            em_scores = []
                            f1_scores = []
                            latencies = []
                            total_input_toks = 0
                            total_output_toks = 0

                            for q, resp in zip(questions, responses):
                                if resp.response_status == ResponseStatus.SUCCESS:
                                    em = 1.0 if any(ref.lower() in resp.generated_answer.lower() for ref in q.reference_answers) else 0.0
                                    em_scores.append(em)

                                    # Simple token F1 calculation
                                    gen_words = set(resp.normalized_answer.lower().split())
                                    ref_words = set(q.reference_answers[0].lower().split())
                                    common = gen_words.intersection(ref_words)
                                    f1 = (2 * len(common)) / max(1, len(gen_words) + len(ref_words))
                                    f1_scores.append(f1)

                                    latencies.append(resp.end_to_end_latency_ms)
                                    total_input_toks += resp.input_token_count
                                    total_output_toks += resp.output_token_count

                            avg_em = sum(em_scores) / max(1, len(em_scores)) if em_scores else 0.0
                            avg_f1 = sum(f1_scores) / max(1, len(f1_scores)) if f1_scores else 0.0
                            mean_lat = sum(latencies) / max(1, len(latencies)) if latencies else 0.0
                            latencies_sorted = sorted(latencies) if latencies else [0.0]
                            p50 = latencies_sorted[int(len(latencies_sorted) * 0.5)]
                            p95 = latencies_sorted[min(len(latencies_sorted) - 1, int(len(latencies_sorted) * 0.95))]
                            p99 = latencies_sorted[min(len(latencies_sorted) - 1, int(len(latencies_sorted) * 0.99))]

                            duration_sec = max(0.001, end_time - start_time)
                            throughput_rps = len(responses) / duration_sec
                            tokens_per_sec = total_output_toks / duration_sec
                            est_joules = duration_sec * 25.0  # Heuristic power
                            est_cost = (duration_sec / 3600.0) * 0.50

                            metrics = {
                                "exact_match": round(avg_em, 4),
                                "token_f1": round(avg_f1, 4),
                                "mean_latency_ms": round(mean_lat, 2),
                                "p50_latency_ms": round(p50, 2),
                                "p95_latency_ms": round(p95, 2),
                                "p99_latency_ms": round(p99, 2),
                                "throughput_rps": round(throughput_rps, 2),
                                "output_tokens_per_sec": round(tokens_per_sec, 2),
                                "total_joules": round(est_joules, 2),
                                "joules_per_request": round(est_joules / max(1, len(responses)), 2),
                                "cost_usd": round(est_cost, 5),
                            }
                            self.store.record_run_metrics(run_id=run_id, metrics=metrics)

                            # Create RunManifest
                            manifest = ProvenanceCollector.create_manifest(
                                run_id=run_id,
                                experiment_id=self.config.experiment_id,
                                experiment_name=self.config.name,
                                dataset_name=self.config.workload.dataset_name,
                                dataset_split=self.config.workload.split,
                                corpus_sha256=corpus_hash,
                                index_sha256=index_hash,
                                embedding_model_name=vector_store.model_name,
                                framework=framework,
                                framework_version="1.0.0",
                                model_identifier=model,
                                inference_endpoint=self.config.serving_endpoint,
                                serving_engine=self.config.serving_engine,
                                concurrency_level=concurrency,
                                retrieval_top_k=depth,
                                context_budget_tokens=self.config.retrieval_defaults.context_budget_tokens,
                                random_seed=self.config.workload.random_seed + rep,
                                repetition_index=rep,
                                warmup_count=matrix.warmup_requests,
                                measured_count=len(responses),
                            )
                            completed_manifests.append(manifest)

                            lifecycle.transition_to(RunState.COMPLETED)
                            self.store.update_run_status(
                                run_id=run_id,
                                status=RunState.COMPLETED.value,
                                completed_requests=len(responses),
                                failed_requests=0,
                                manifest_data=manifest.model_dump(),
                                end_time=end_time,
                            )

        return completed_manifests
