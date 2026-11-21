"""
Integration tests for Storage & Analytical Query Engine.
Verifies Parquet writer and DuckDB SQL percentile calculations.
"""

import pytest
from pathlib import Path

from benchmark.core.contracts.response import BenchmarkResponse, ResponseStatus, StageTimings
from benchmark.core.contracts.telemetry import GPUSample, HostSample, SpanRecord
from benchmark.storage.parquet.writer import ParquetWriter
from benchmark.storage.duckdb.analytics import DuckDBAnalytics


def test_parquet_writer_and_duckdb_analytics(tmp_path: Path):
    writer = ParquetWriter(base_dir=tmp_path)
    run_id = "run_storage_001"

    # Create dummy responses with latencies
    responses = []
    latencies = [10.0, 20.0, 30.0, 40.0, 50.0, 100.0]
    for i, lat in enumerate(latencies):
        resp = BenchmarkResponse(
            request_id=f"req_{i}",
            run_id=run_id,
            framework="native",
            model="qwen",
            generated_answer="Answer text",
            response_status=ResponseStatus.SUCCESS,
            input_token_count=100,
            output_token_count=20,
            end_to_end_latency_ms=lat,
            stage_timings=StageTimings(retrieve_ms=5.0, ttft_ms=lat * 0.4, decode_ms=lat * 0.6),
            trace_id="trc_001",
        )
        responses.append(resp)

    spans = [
        SpanRecord(
            trace_id="trc_001",
            run_id=run_id,
            span_name="retrieve",
            start_ns=1000,
            end_ns=6000,
            duration_ms=5.0,
        )
    ]

    host_samples = [
        HostSample(run_id=run_id, cpu_percent_total=15.0, memory_rss_mb=256.0)
    ]

    gpu_samples = [
        GPUSample(run_id=run_id, power_watts=25.0, temperature_c=50.0)
    ]

    # Write to Parquet
    run_dir = writer.write_run_records(
        run_id=run_id,
        responses=responses,
        spans=spans,
        host_samples=host_samples,
        gpu_samples=gpu_samples,
    )

    assert (run_dir / "responses.parquet").exists()
    assert (run_dir / "stage_spans.parquet").exists()
    assert (run_dir / "host_samples.parquet").exists()
    assert (run_dir / "gpu_samples.parquet").exists()

    # Query via DuckDB
    analytics = DuckDBAnalytics(runs_dir=tmp_path)
    df_resp = analytics.query_responses(run_id=run_id)
    assert len(df_resp) == 6
    assert "timing_retrieve_ms" in df_resp.columns

    percentiles = analytics.query_latency_percentiles(run_id=run_id)
    assert percentiles["total_requests"] == 6
    assert percentiles["p50"] > 0.0
    assert percentiles["p95"] >= percentiles["p50"]
    assert percentiles["p99"] >= percentiles["p95"]

    df_comp = analytics.query_framework_comparison(experiment_id="exp")
    assert len(df_comp) == 1
    assert df_comp["framework"].iloc[0] == "native"
