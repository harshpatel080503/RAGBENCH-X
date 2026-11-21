"""
Integration tests for Benchmark Controller & Experiment Runner.
Executes an end-to-end matrix, tests concurrency scheduler, and verifies persistence.
"""

import pytest
from pathlib import Path

from benchmark.controller.execution.runner import ExperimentRunner
from benchmark.controller.manifests.config import (
    ExperimentConfig,
    ExperimentMatrix,
    WorkloadConfig,
)
from benchmark.storage.metadata.db import MetadataStore


@pytest.mark.asyncio
async def test_experiment_runner_end_to_end_matrix(tmp_path: Path):
    db_file = tmp_path / "ctrl_test.db"
    store = MetadataStore(db_file)

    cfg = ExperimentConfig(
        experiment_id="exp_matrix_pilot",
        name="Pilot Matrix Runner Test",
        track="track_a_standard",
        serving_engine="mock",
        workload=WorkloadConfig(sample_size=3),
        matrix=ExperimentMatrix(
            frameworks=["native"],
            models=["mock_deterministic"],
            retrieval_depths=[1, 3],  # 2 cells
            concurrency_levels=[1],
            repetitions=1,
            warmup_requests=1,
        ),
    )

    runner = ExperimentRunner(config=cfg, metadata_store=store)

    progress_events = []
    def on_progress(run_id, done, total, resp):
        progress_events.append((run_id, done, total))

    manifests = await runner.run_experiment(on_run_progress=on_progress)

    # 2 retrieval depths * 1 rep = 2 completed runs
    assert len(manifests) == 2
    assert len(progress_events) >= 6

    # Verify database state
    runs = store.list_runs_for_experiment("exp_matrix_pilot")
    assert len(runs) == 2
    for r in runs:
        assert r["status"] == "COMPLETED"
        assert r["completed_requests"] == 3
        assert r["manifest_json"] is not None

    # Verify manifest provenance
    m = manifests[0]
    assert len(m.corpus_sha256) == 64
    assert len(m.index_sha256) == 64
    assert m.concurrency_level == 1
    assert m.framework == "native"
