"""
Unit tests for Pre-Flight Matrix Estimator and Configuration loader.
"""

import pytest
from pathlib import Path
from benchmark.controller.manifests.config import (
    ExperimentConfig,
    ExperimentMatrix,
    WorkloadConfig,
)
from benchmark.controller.scheduling.estimator import WorkloadEstimator


def test_experiment_config_hashing_and_yaml(tmp_path: Path):
    cfg = ExperimentConfig(
        experiment_id="exp_test_001",
        name="Test Pilot Experiment",
        workload=WorkloadConfig(sample_size=10),
        matrix=ExperimentMatrix(
            frameworks=["native", "langchain"],
            models=["qwen2.5:0.5b"],
            retrieval_depths=[1, 3],
            concurrency_levels=[1],
            repetitions=2,
            warmup_requests=1,
        ),
    )
    
    h1 = cfg.compute_config_hash()
    assert isinstance(h1, str)
    assert len(h1) == 64  # SHA-256

    yaml_file = tmp_path / "test_exp.yaml"
    cfg.to_yaml(yaml_file)
    assert yaml_file.exists()

    loaded = ExperimentConfig.from_yaml(yaml_file)
    assert loaded.experiment_id == cfg.experiment_id
    assert loaded.compute_config_hash() == h1


def test_workload_estimator_calculations():
    cfg = ExperimentConfig(
        experiment_id="exp_calc",
        name="Calc Experiment",
        workload=WorkloadConfig(sample_size=10),
        matrix=ExperimentMatrix(
            frameworks=["native", "langchain"],       # 2
            models=["qwen2.5:0.5b"],                   # 1
            retrieval_depths=[1, 5],                  # 2
            concurrency_levels=[1, 4],                # 2
            repetitions=3,                            # 3
            warmup_requests=2,                        # 2
        ),
    )
    # combinations = 2 * 1 * 2 * 2 = 8
    # total_runs = 8 * 3 = 24
    # warmup_total = 24 * 2 = 48
    # measured_total = 24 * 10 = 240
    # total_requests = 48 + 240 = 288

    estimation = WorkloadEstimator.estimate(cfg)
    assert estimation.total_combinations == 8
    assert estimation.total_runs == 24
    assert estimation.total_warmup_requests == 48
    assert estimation.total_measured_requests == 240
    assert estimation.total_requests == 288
    assert estimation.estimated_total_tokens > 0
    assert estimation.estimated_runtime_seconds > 0
    assert estimation.is_safe_to_execute_locally is True


def test_workload_estimator_warning_for_large_model():
    cfg = ExperimentConfig(
        experiment_id="exp_large_warn",
        name="Large Model Exp",
        matrix=ExperimentMatrix(
            frameworks=["native"],
            models=["llama-3-70b"],  # Exceeds local 4GB GPU
            retrieval_depths=[3],
            concurrency_levels=[1],
            repetitions=1,
        ),
    )
    estimation = WorkloadEstimator.estimate(cfg)
    assert estimation.is_safe_to_execute_locally is False
    assert any("4GB VRAM" in w for w in estimation.safety_warnings)
