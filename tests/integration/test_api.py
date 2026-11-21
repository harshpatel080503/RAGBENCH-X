"""
Integration tests for FastAPI Control Plane and Analytics Endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_api_health_and_capabilities():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

    res_cap = client.get("/api/system/capabilities")
    assert res_cap.status_code == 200
    data = res_cap.json()
    assert "accelerator" in data
    assert "host" in data
    assert "active_profiles" in data


def test_api_registries():
    res_m = client.get("/api/registries/models")
    assert res_m.status_code == 200
    models = res_m.json()
    assert len(models) >= 4
    model_ids = [m["model_id"] for m in models]
    assert "mock_deterministic" in model_ids

    res_f = client.get("/api/registries/frameworks")
    assert res_f.status_code == 200
    frameworks = res_f.json()
    assert len(frameworks) >= 4
    fw_ids = [f["id"] for f in frameworks]
    assert "native" in fw_ids
    assert "langchain" in fw_ids


def test_api_experiment_validation_and_creation():
    cfg = {
        "experiment_id": "exp_api_test_01",
        "name": "API Test Experiment",
        "track": "track_a_standard",
        "workload": {"sample_size": 10},
        "matrix": {
            "frameworks": ["native", "langchain"],
            "models": ["mock_deterministic"],
            "retrieval_depths": [1, 3],
            "concurrency_levels": [1],
            "repetitions": 1,
            "warmup_requests": 1,
        },
    }

    # Validate
    res_val = client.post("/api/experiments/validate", json=cfg)
    assert res_val.status_code == 200
    val_data = res_val.json()
    assert "config_hash" in val_data
    assert val_data["estimation"]["total_combinations"] == 4
    assert val_data["estimation"]["is_safe_to_execute_locally"] is True

    # Create
    res_create = client.post("/api/experiments", json=cfg)
    assert res_create.status_code == 200
    assert res_create.json()["status"] == "created"

    # List
    res_list = client.get("/api/experiments")
    assert res_list.status_code == 200
    exps = res_list.json()
    assert any(e["experiment_id"] == "exp_api_test_01" for e in exps)


def test_api_results_and_pareto():
    res_comp = client.get("/api/results/comparison")
    assert res_comp.status_code == 200
    comp = res_comp.json()
    assert len(comp) >= 1

    # Pareto without constraints
    res_pareto = client.post("/api/results/pareto", json={})
    assert res_pareto.status_code == 200
    points = res_pareto.json()
    assert len(points) >= 4
    optimal_count = sum(1 for p in points if p["is_pareto_optimal"])
    assert optimal_count >= 1

    # Pareto with constraint
    res_constrained = client.post("/api/results/pareto", json={"min_quality": 0.85})
    assert res_constrained.status_code == 200
    con_points = res_constrained.json()
    for p in con_points:
        if p["quality_score"] < 0.85:
            assert p["meets_constraints"] is False
            assert p["is_pareto_optimal"] is False
