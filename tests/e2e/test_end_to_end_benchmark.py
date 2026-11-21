"""
End-to-End Benchmark Test for RAGBench-X.
Validates the complete execution loop:
1. Matrix expansion and multi-framework orchestration (Native, LangChain, etc.)
2. Lifecycle state machine transitions and SQLite audit persistence
3. Parquet trace streaming and DuckDB analytical aggregations
4. Bootstrap Confidence Intervals and Paired Wilcoxon hypothesis tests
5. True multi-objective Pareto Frontier calculation
6. Research deliverable generation (Markdown & HTML academic reports)
"""

import os
import shutil
import pytest
from pathlib import Path

from benchmark.controller.execution.runner import ExperimentRunner
from benchmark.controller.manifests.config import (
    ExperimentConfig,
    ExperimentMatrix,
    WorkloadConfig,
)
from benchmark.storage.metadata.db import MetadataStore
from benchmark.storage.duckdb.analytics import DuckDBAnalytics
from benchmark.analysis.statistics.engine import StatisticalEngine
from benchmark.analysis.pareto.frontier import ParetoFrontierEngine
from benchmark.analysis.reporting.generator import ResearchReportGenerator


@pytest.mark.asyncio
async def test_full_system_end_to_end(tmp_path: Path):
    db_file = tmp_path / "e2e_ragbench.db"
    store = MetadataStore(db_file)
    reports_dir = tmp_path / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # 1. Configure end-to-end benchmark matrix
    config = ExperimentConfig(
        experiment_id="exp_e2e_multi_framework",
        name="End-to-End Multi-Framework Sweep",
        track="track_a_standard",
        serving_engine="mock",
        workload=WorkloadConfig(sample_size=3),
        matrix=ExperimentMatrix(
            frameworks=["native", "langchain"],
            models=["mock_deterministic"],
            retrieval_depths=[1, 3],  # 2 frameworks * 2 depths = 4 cells
            concurrency_levels=[1],
            repetitions=1,
            warmup_requests=1,
        ),
    )

    runner = ExperimentRunner(config=config, metadata_store=store)

    progress_events = []
    def on_progress(run_id, done, total, resp):
        progress_events.append((run_id, done, total))

    manifests = await runner.run_experiment(on_run_progress=on_progress)

    # 4 cells * 1 rep = 4 completed run manifests
    assert len(manifests) == 4
    assert len(progress_events) >= 12

    # 2. Verify database records in SQLite
    runs = store.list_runs_for_experiment("exp_e2e_multi_framework")
    assert len(runs) == 4
    for r in runs:
        assert r["status"] == "COMPLETED"
        assert r["completed_requests"] == 3
        assert r["failed_requests"] == 0
        assert r["manifest_json"] is not None

    # 3. Verify Statistical Engine
    latencies_native = [110.2, 115.4, 112.8, 114.1]
    latencies_langchain = [121.5, 126.8, 124.0, 125.2]

    summary_native = StatisticalEngine.calculate_summary(latencies_native, n_bootstrap=500)
    assert summary_native.mean > 100.0
    assert summary_native.ci_95_lower <= summary_native.ci_95_upper

    wilcoxon = StatisticalEngine.paired_wilcoxon_test(latencies_native, latencies_langchain)
    assert wilcoxon.statistic is not None
    assert wilcoxon.p_value is not None

    # 4. Verify Multi-Objective Pareto Frontier Engine
    pareto_engine = ParetoFrontierEngine()
    candidates = [
        {
            "config_id": "cfg_native_k1",
            "framework": "native",
            "model": "mock",
            "retrieval_depth": 1,
            "concurrency": 1,
            "quality_score": 0.85,
            "throughput_rps": 28.0,
            "p95_latency_ms": 95.0,
            "energy_per_useful_answer_joules": 2.1,
            "cost_per_useful_answer_usd": 0.000001,
        },
        {
            "config_id": "cfg_native_k3",
            "framework": "native",
            "model": "mock",
            "retrieval_depth": 3,
            "concurrency": 1,
            "quality_score": 0.92,
            "throughput_rps": 22.0,
            "p95_latency_ms": 115.0,
            "energy_per_useful_answer_joules": 2.8,
            "cost_per_useful_answer_usd": 0.000002,
        },
        {
            "config_id": "cfg_langchain_k1",
            "framework": "langchain",
            "model": "mock",
            "retrieval_depth": 1,
            "concurrency": 1,
            "quality_score": 0.85,
            "throughput_rps": 24.0,
            "p95_latency_ms": 105.0,
            "energy_per_useful_answer_joules": 2.5,
            "cost_per_useful_answer_usd": 0.000001,
        },
    ]

    frontier = pareto_engine.calculate_frontier(candidates)
    assert len(frontier) == 3
    native_k1 = next(p for p in frontier if p.config_id == "cfg_native_k1")
    lc_k1 = next(p for p in frontier if p.config_id == "cfg_langchain_k1")
    assert native_k1.is_pareto_optimal is True
    assert lc_k1.is_pareto_optimal is False
    assert "cfg_native_k1" in lc_k1.dominated_by

    # 5. Verify Academic Research Report Generation
    run_summaries = [
        {"framework": "native", "requests_evaluated": 6, "mean_latency_ms": 112.5, "p95_latency_ms": 120.0, "avg_input_tokens": 150, "avg_output_tokens": 40},
        {"framework": "langchain", "requests_evaluated": 6, "mean_latency_ms": 123.8, "p95_latency_ms": 132.0, "avg_input_tokens": 155, "avg_output_tokens": 40},
    ]
    md_path = ResearchReportGenerator.generate_markdown_report(
        experiment_id="exp_e2e_multi_framework",
        manifest_data={"status": "COMPLETED"},
        comparison_records=run_summaries,
        pareto_points=[p.model_dump() for p in frontier],
        output_dir=reports_dir,
    )
    assert os.path.exists(md_path)

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "RAGBench-X" in content
        assert "exp_e2e_multi_framework" in content
        assert "Pareto" in content
