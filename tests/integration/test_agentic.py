"""
Integration tests for Track B: Agentic RAG Workflows.
Verifies multi-step planning, tool invocations, and marginal agent tax measurement.
"""

import pytest
from benchmark.adapters.agent_adapters.multi_agent import AgenticRAGAdapter
from benchmark.core.contracts.request import BenchmarkRequest, GenerationConfig, RetrievalConfig, TaskType
from benchmark.core.contracts.response import ResponseStatus
from benchmark.core.retrieval.chunker import DocumentChunker
from benchmark.core.retrieval.retriever import SharedRetriever
from benchmark.core.retrieval.vector_store import VectorStore
from benchmark.serving.clients.mock_client import MockInferenceClient


@pytest.fixture
def agent_pipeline():
    docs = [
        {"title": "Shirley Temple", "text": "Shirley Temple was an American diplomat who served as Chief of Protocol of the United States."},
        {"title": "Corliss Archer", "text": "Corliss Archer was a fictional teenager portrayed by Shirley Temple in Kiss and Tell."},
    ]
    chunker = DocumentChunker(target_chunk_size=50)
    chunks = chunker.chunk_documents(docs)

    store = VectorStore(index_name="agent_test_idx")
    store.build_index(chunks)
    retriever = SharedRetriever(store)
    client = MockInferenceClient(simulated_latency_ms=10.0)

    adapter = AgenticRAGAdapter(retriever=retriever, inference_client=client)
    return adapter


@pytest.mark.asyncio
async def test_agentic_workflow_execution(agent_pipeline):
    adapter = agent_pipeline

    req = BenchmarkRequest(
        run_id="run_agent_001",
        experiment_id="exp_agent_pilot",
        question_id="q_agent_1",
        question_text="What government position was held by the woman who portrayed Corliss Archer?",
        task_type=TaskType.AGENTIC_RESEARCH,
        framework_name="langgraph_agent",
        model_identifier="mock_deterministic",
        retrieval_configuration=RetrievalConfig(top_k=2),
        generation_configuration=GenerationConfig(temperature=0.0),
    )

    resp = await adapter.run(req)

    assert resp.response_status == ResponseStatus.SUCCESS
    assert resp.framework == "langgraph_agent"
    assert resp.number_of_agent_steps >= 3  # Plan + search + get_chunks + synth
    assert resp.number_of_tool_calls >= 2
    assert resp.number_of_llm_calls >= 2   # Planning call + final synthesis call
    assert resp.input_token_count > 0
    assert resp.output_token_count > 0
    assert len(resp.citations) >= 1
    assert "Chief of Protocol" in resp.generated_answer
