"""
Unit tests for SQLite Metadata Database Store.
"""

import pytest
from pathlib import Path
from benchmark.storage.metadata.db import MetadataStore


def test_metadata_store_crud(tmp_path: Path):
    db_file = tmp_path / "test_ragbench.db"
    store = MetadataStore(db_file)
    assert db_file.exists()

    # 1. Register Experiment
    store.register_experiment(
        experiment_id="exp_001",
        name="HotpotQA Native vs LC",
        track="track_a_standard",
        description="Testing baseline overhead",
        config_hash="abc123hash",
        config_data={"sample_size": 20},
    )

    exps = store.list_experiments()
    assert len(exps) == 1
    assert exps[0]["experiment_id"] == "exp_001"
    assert exps[0]["track"] == "track_a_standard"

    # 2. Register Run
    store.register_run(
        run_id="run_101",
        experiment_id="exp_001",
        framework="native",
        model="qwen2.5:0.5b",
        dataset="hotpotqa_pilot",
        retrieval_depth=3,
        concurrency=1,
        repetition_index=1,
        status="QUEUED",
        total_requests=20,
    )

    run = store.get_run("run_101")
    assert run is not None
    assert run["status"] == "QUEUED"
    assert run["total_requests"] == 20

    # 3. Update Run Status
    store.update_run_status(
        run_id="run_101",
        status="COMPLETED",
        completed_requests=20,
        failed_requests=0,
    )
    updated_run = store.get_run("run_101")
    assert updated_run["status"] == "COMPLETED"
    assert updated_run["completed_requests"] == 20

    # 4. Record Run Metrics
    store.record_run_metrics(
        run_id="run_101",
        metrics={
            "exact_match": 0.65,
            "token_f1": 0.82,
            "mean_latency_ms": 115.4,
            "p95_latency_ms": 160.2,
            "throughput_rps": 8.5,
            "total_joules": 450.0,
            "cost_usd": 0.002,
        },
    )

    runs = store.list_runs_for_experiment("exp_001")
    assert len(runs) == 1
    assert runs[0]["run_id"] == "run_101"
