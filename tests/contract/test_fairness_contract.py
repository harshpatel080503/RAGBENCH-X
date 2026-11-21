"""
Contract Tests: Fairness Contract & Adapter Normalization
Verifies that all Track A framework adapters conform strictly to Invariant A and B.
"""

import pytest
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
from benchmark.adapters.langchain.lc_adapter import LangChainRAGAdapter
from benchmark.adapters.llamaindex.li_adapter import LlamaIndexRAGAdapter
from benchmark.adapters.langgraph.lg_rag import LangGraphStandardRAGAdapter


@pytest.fixture
def shared_services():
    docs = [
        {"title": "Tennis Venue", "text": "Arthur Ashe Stadium hosts the US Open tennis championship in New York."},
        {"title": "Film Director", "text": "Christopher Nolan directed Inception, starring Leonardo DiCaprio."},
    ]
    chunker = DocumentChunker(target_chunk_size=50)
    chunks = chunker.chunk_documents(docs)

    store = VectorStore(index_name="contract_index")
    store.build_index(chunks)
    retriever = SharedRetriever(store)
    client = MockInferenceClient(simulated_latency_ms=5.0)

    adapters = [
        NativeRAGAdapter(retriever=retriever, inference_client=client),
        LangChainRAGAdapter(retriever=retriever, inference_client=client),
        LlamaIndexRAGAdapter(retriever=retriever, inference_client=client),
        LangGraphStandardRAGAdapter(retriever=retriever, inference_client=client),
    ]

    return adapters, retriever, chunks


@pytest.mark.asyncio
async def test_fairness_contract_all_adapters_produce_valid_response(shared_services):
    adapters, _, _ = shared_services

    req = BenchmarkRequest(
        run_id="run_contract_001",
        experiment_id="exp_contract_test",
        question_id="q_contract_1",
        question_text="What championship is played at Arthur Ashe Stadium?",
        task_type=TaskType.FACTUAL_QA,
        framework_name="placeholder",
        model_identifier="mock_deterministic",
        retrieval_configuration=RetrievalConfig(top_k=1),
        generation_configuration=GenerationConfig(temperature=0.0, seed=42),
    )

    for adapter in adapters:
        req_copy = BenchmarkRequest(**req.model_dump())
        req_copy.framework_name = adapter.framework_name

        resp = await adapter.run(req_copy)

        # 1. Status and Framework assertion
        assert resp.response_status == ResponseStatus.SUCCESS
        assert resp.framework == adapter.framework_name

        # 2. Grounding & Citations
        assert len(resp.retrieved_chunk_ids) == 1
        assert "tennis" in resp.generated_answer.lower()
        assert resp.input_token_count > 0
        assert resp.output_token_count > 0

        # 3. Stage Timings present
        assert resp.stage_timings.retrieve_ms >= 0.0
        assert resp.stage_timings.prompt_build_ms >= 0.0
        assert resp.stage_timings.ttft_ms >= 0.0
        assert resp.stage_timings.decode_ms >= 0.0


@pytest.mark.asyncio
async def test_fixed_evidence_replay_contract_equivalence(shared_services):
    """
    Fixed-Evidence Replay Mode:
    All 4 adapters receive identical context chunks and must achieve 0.0ms retrieval latency.
    """
    adapters, _, _ = shared_services

    replay_chunk = ReplayChunk(
        chunk_id="chk_replay_1",
        document_id="Tennis Venue",
        text="Arthur Ashe Stadium hosts the US Open tennis championship in New York.",
        retrieval_score=1.0,
        rank=1,
    )

    req = BenchmarkRequest(
        run_id="run_contract_replay",
        experiment_id="exp_replay_test",
        question_id="q_replay_1",
        question_text="Where is the tennis championship hosted?",
        task_type=TaskType.FACTUAL_QA,
        framework_name="placeholder",
        model_identifier="mock_deterministic",
        replay_chunks=[replay_chunk],
    )

    answers = []
    for adapter in adapters:
        req_copy = BenchmarkRequest(**req.model_dump())
        req_copy.framework_name = adapter.framework_name

        resp = await adapter.run(req_copy)

        assert resp.response_status == ResponseStatus.SUCCESS
        assert resp.stage_timings.retrieve_ms == 0.0  # Bypassed
        assert resp.retrieved_chunk_ids == ["chk_replay_1"]
        answers.append(resp.normalized_answer)

    # All adapters produced semantically grounded responses from identical input
    for ans in answers:
        assert "tennis" in ans.lower()
