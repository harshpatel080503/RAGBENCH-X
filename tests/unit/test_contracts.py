"""
Unit tests for RAGBench-X standard data contracts.
Verifies serialization, validation, and schema invariants.
"""

import pytest
from pydantic import ValidationError
from benchmark.core.contracts.request import (
    BenchmarkRequest,
    TaskType,
    RetrievalConfig,
    GenerationConfig,
    EvaluatorMetadata,
    ReplayChunk,
)
from benchmark.core.contracts.response import (
    BenchmarkResponse,
    ResponseStatus,
    Citation,
    StageTimings,
)
from benchmark.core.contracts.telemetry import (
    SpanRecord,
    HostSample,
    GPUSample,
    RunManifest,
)


def test_benchmark_request_creation_and_defaults():
    req = BenchmarkRequest(
        run_id="run_001",
        experiment_id="exp_pilot",
        question_id="q_101",
        question_text="What is the capital of France?",
        framework_name="native",
        model_identifier="qwen2.5:0.5b",
    )
    assert req.task_type == TaskType.FACTUAL_QA
    assert req.retrieval_configuration.top_k == 3
    assert req.generation_configuration.temperature == 0.0
    assert req.generation_configuration.seed == 42
    assert req.trace_context.trace_id is not None
    assert req.replay_chunks is None
    assert req.evaluator_metadata is None


def test_benchmark_request_with_replay_and_evaluator():
    chunk = ReplayChunk(
        chunk_id="chk_1",
        document_id="doc_1",
        text="Paris is the capital of France.",
        retrieval_score=0.95,
        rank=1,
    )
    eval_meta = EvaluatorMetadata(
        reference_answers=["Paris"],
        gold_supporting_chunk_ids=["chk_1"],
    )
    req = BenchmarkRequest(
        run_id="run_002",
        experiment_id="exp_replay",
        question_id="q_102",
        question_text="Capital of France?",
        framework_name="langchain",
        model_identifier="qwen2.5:0.5b",
        replay_chunks=[chunk],
        evaluator_metadata=eval_meta,
    )
    assert len(req.replay_chunks) == 1
    assert req.replay_chunks[0].chunk_id == "chk_1"
    assert req.evaluator_metadata.reference_answers == ["Paris"]


def test_benchmark_request_validation_failure():
    with pytest.raises(ValidationError):
        # Empty question_text violates min_length=1
        BenchmarkRequest(
            run_id="run_001",
            experiment_id="exp_1",
            question_id="q_1",
            question_text="",
            framework_name="native",
            model_identifier="qwen",
        )


def test_benchmark_response_creation():
    citation = Citation(
        document_id="doc_1",
        chunk_id="chk_1",
        quote_text="Paris is the capital",
    )
    timings = StageTimings(
        retrieve_ms=12.5,
        ttft_ms=45.0,
        decode_ms=80.0,
        orchestration_in_ms=1.2,
    )
    resp = BenchmarkResponse(
        request_id="req_123",
        run_id="run_001",
        framework="native",
        model="qwen2.5:0.5b",
        generated_answer="Paris",
        citations=[citation],
        retrieved_chunk_ids=["chk_1"],
        retrieval_scores=[0.95],
        response_status=ResponseStatus.SUCCESS,
        input_token_count=150,
        output_token_count=10,
        end_to_end_latency_ms=138.7,
        stage_timings=timings,
        trace_id="trc_999",
    )
    assert resp.response_status == ResponseStatus.SUCCESS
    assert len(resp.citations) == 1
    assert resp.citations[0].document_id == "doc_1"
    assert resp.stage_timings.retrieve_ms == 12.5
    assert resp.input_token_count == 150


def test_telemetry_samples():
    host_s = HostSample(
        run_id="run_001",
        cpu_percent_total=18.5,
        memory_rss_mb=512.0,
    )
    assert host_s.cpu_percent_total == 18.5

    gpu_s = GPUSample(
        run_id="run_001",
        device_name="GTX 1650 Ti",
        gpu_util_percent=42.0,
        memory_used_mb=1200.0,
        power_watts=34.5,
        temperature_c=58.0,
    )
    assert gpu_s.power_watts == 34.5
    assert gpu_s.measurement_source == "NVML"
