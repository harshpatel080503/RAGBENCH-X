"""
Integration tests for Track A: Native Python RAG Baseline.
Verifies end-to-end execution, microsecond stage tracing, citation extraction, and replay mode.
"""

import pytest
from pathlib import Path

from benchmark.core.contracts.request import (
    BenchmarkRequest,
    GenerationConfig,
    ReplayChunk,
    RetrievalConfig,
    TaskType,
)
from benchmark.core.contracts.response import ResponseStatus
from benchmark.core.retrieval.chunker import DocumentChunker
from benchmark.core.retrieval.retriever import SharedRetriever
from benchmark.core.retrieval.vector_store import VectorStore
from benchmark.serving.clients.mock_client import MockInferenceClient
from benchmark.adapters.native.native_rag import NativeRAGAdapter


@pytest.fixture
def test_pipeline():
    docs = [
        {"title": "Scott Derrickson", "text": "Scott Derrickson is an American filmmaker who directed Doctor Strange."},
        {"title": "Ed Wood", "text": "Ed Wood was an American filmmaker known for low-budget science fiction films."},
        {"title": "Arthur Ashe", "text": "Arthur Ashe was a professional tennis player who won three Grand Slam titles."},
    ]
    chunker = DocumentChunker(target_chunk_size=50)
    chunks = chunker.chunk_documents(docs)

    store = VectorStore(index_name="int_test_index")
    store.build_index(chunks)
    retriever = SharedRetriever(store)
    client = MockInferenceClient(simulated_latency_ms=10.0)
    adapter = NativeRAGAdapter(retriever=retriever, inference_client=client)

    return adapter, chunks


@pytest.mark.asyncio
async def test_native_rag_end_to_end_execution(test_pipeline):
    adapter, _ = test_pipeline

    req = BenchmarkRequest(
        run_id="run_int_001",
        experiment_id="exp_int_native",
        question_id="q_001",
        question_text="Were Scott Derrickson and Ed Wood of the same nationality?",
        task_type=TaskType.REASONING,
        framework_name="native",
        model_identifier="mock_deterministic",
        retrieval_configuration=RetrievalConfig(top_k=2),
        generation_configuration=GenerationConfig(temperature=0.0),
    )

    resp = await adapter.run(req)

    assert resp.response_status == ResponseStatus.SUCCESS
    assert resp.framework == "native"
    assert "American filmmakers" in resp.generated_answer
    assert len(resp.retrieved_chunk_ids) == 2
    assert len(resp.citations) >= 1
    assert resp.input_token_count > 0
    assert resp.output_token_count > 0
    assert resp.end_to_end_latency_ms > 0.0

    # Verify stage timings
    assert resp.stage_timings.retrieve_ms >= 0.0
    assert resp.stage_timings.prompt_build_ms >= 0.0
    assert resp.stage_timings.ttft_ms >= 0.0
    assert resp.stage_timings.decode_ms >= 0.0


@pytest.mark.asyncio
async def test_native_rag_fixed_evidence_replay_mode(test_pipeline):
    adapter, chunks = test_pipeline

    replay_chunk = ReplayChunk(
        chunk_id="custom_chunk_99",
        document_id="CustomDoc",
        text="Arthur Ashe won Grand Slam tennis titles.",
        retrieval_score=0.99,
        rank=1,
    )

    req = BenchmarkRequest(
        run_id="run_int_002",
        experiment_id="exp_int_replay",
        question_id="q_002",
        question_text="What sport did Arthur Ashe play?",
        task_type=TaskType.FACTUAL_QA,
        framework_name="native",
        model_identifier="mock_deterministic",
        replay_chunks=[replay_chunk],
    )

    resp = await adapter.run(req)

    assert resp.response_status == ResponseStatus.SUCCESS
    # In replay mode, retrieval latency should be 0.0 because vector search was bypassed
    assert resp.stage_timings.retrieve_ms == 0.0
    assert resp.retrieved_chunk_ids == ["custom_chunk_99"]
    assert resp.number_of_retrieval_calls == 0
