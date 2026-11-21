"""
RAGBench-X: Track A LangChain RAG Adapter
Implements LCEL (LangChain Expression Language) pipeline using shared retrieval and inference.
"""

from __future__ import annotations
import time
import re
from typing import List, Optional

from benchmark.adapters.base import BaseAdapter
from benchmark.core.contracts.request import BenchmarkRequest, ReplayChunk
from benchmark.core.contracts.response import BenchmarkResponse, Citation, ResponseStatus, StageTimings
from benchmark.core.retrieval.retriever import SharedRetriever
from benchmark.serving.clients.base import BaseInferenceClient


class LangChainRAGAdapter(BaseAdapter):
    """
    LangChain LCEL adapter for Track A.
    Measures framework orchestration abstraction tax relative to Native baseline.
    """

    @property
    def framework_name(self) -> str:
        return "langchain"

    async def run(self, request: BenchmarkRequest) -> BenchmarkResponse:
        start_ns = time.perf_counter_ns()
        stage_timings = StageTimings()

        # 1. Orchestration In (LangChain pipeline setup & input parsing)
        orch_in_start = time.perf_counter_ns()
        query = request.question_text

        try:
            from langchain_core.prompts import PromptTemplate
            prompt_template = PromptTemplate.from_template(
                "Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
            )
        except ImportError:
            prompt_template = None

        stage_timings.orchestration_in_ms = (time.perf_counter_ns() - orch_in_start) / 1_000_000.0

        # 2. Retrieval or Replay
        retrieved_chunks: List[ReplayChunk] = []
        if request.replay_chunks is not None:
            retrieved_chunks = request.replay_chunks
            stage_timings.retrieve_ms = 0.0
        else:
            ret_start = time.perf_counter_ns()
            ret_context = self.retriever.retrieve(query=query, config=request.retrieval_configuration)
            stage_timings.retrieve_ms = (time.perf_counter_ns() - ret_start) / 1_000_000.0
            retrieved_chunks = ret_context.chunks

        retrieved_ids = [c.chunk_id for c in retrieved_chunks]
        retrieval_scores = [c.retrieval_score for c in retrieved_chunks]

        # 3. Prompt Construction via LangChain Template
        prompt_start = time.perf_counter_ns()
        context_body = "\n\n".join([f"[{c.document_id}]: {c.text}" for c in retrieved_chunks])
        if prompt_template is not None:
            formatted_prompt = prompt_template.format(context=context_body, question=query)
        else:
            formatted_prompt = f"Context:\n{context_body}\n\nQuestion: {query}\n\nAnswer:"

        system_prompt = (
            "You are an evidence-grounded research assistant. Answer the user question strictly "
            "based on the provided context. Cite source document IDs using [Doc: <id>]."
        )
        stage_timings.prompt_build_ms = (time.perf_counter_ns() - prompt_start) / 1_000_000.0

        # 4. LLM Inference
        inf_result = await self.inference_client.generate(
            prompt=formatted_prompt,
            system_prompt=system_prompt,
            config=request.generation_configuration,
        )
        stage_timings.ttft_ms = inf_result.ttft_ms
        stage_timings.decode_ms = inf_result.decode_ms

        # 5. Citation Extraction and Output Normalization
        orch_out_start = time.perf_counter_ns()
        citations: List[Citation] = []
        cited_chunks: List[str] = []

        doc_citations = re.findall(r"\[Doc:\s*([^\]]+)\]", inf_result.text)
        for doc_title in set(doc_citations):
            doc_norm = doc_title.lower().replace("_", " ").strip()
            matching_chunks = [
                c for c in retrieved_chunks
                if doc_norm == c.document_id.lower().replace("_", " ").strip()
                or doc_norm in c.document_id.lower().replace("_", " ")
                or c.document_id.lower().replace("_", " ") in doc_norm
            ]
            for mc in matching_chunks:
                citations.append(
                    Citation(
                        document_id=mc.document_id,
                        chunk_id=mc.chunk_id,
                        quote_text=mc.text[:80],
                    )
                )
                cited_chunks.append(mc.chunk_id)

        normalized_answer = re.sub(r"\[Doc:\s*[^\]]+\]", "", inf_result.text).strip()
        stage_timings.orchestration_out_ms = (time.perf_counter_ns() - orch_out_start) / 1_000_000.0

        end_ns = time.perf_counter_ns()
        e2e_ms = (end_ns - start_ns) / 1_000_000.0

        status = ResponseStatus.SUCCESS if inf_result.status == "success" else (
            ResponseStatus.TIMEOUT if inf_result.status == "timeout" else ResponseStatus.ERROR
        )

        return BenchmarkResponse(
            request_id=request.request_id,
            run_id=request.run_id,
            framework=self.framework_name,
            model=request.model_identifier,
            generated_answer=inf_result.text,
            normalized_answer=normalized_answer,
            citations=citations,
            cited_chunk_ids=cited_chunks,
            retrieved_chunk_ids=retrieved_ids,
            retrieval_scores=retrieval_scores,
            response_status=status,
            error_message=inf_result.error_message,
            input_token_count=inf_result.prompt_tokens,
            output_token_count=inf_result.completion_tokens,
            number_of_llm_calls=1,
            number_of_retrieval_calls=1 if request.replay_chunks is None else 0,
            start_timestamp_ns=start_ns,
            end_timestamp_ns=end_ns,
            end_to_end_latency_ms=round(e2e_ms, 3),
            stage_timings=stage_timings,
            trace_id=request.trace_context.trace_id,
        )
