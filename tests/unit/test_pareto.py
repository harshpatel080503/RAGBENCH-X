"""
Unit tests for Multi-Objective Pareto Frontier Engine.
Verifies true non-dominated set calculations and operational constraints filtering.
"""

import pytest
from benchmark.analysis.pareto.frontier import BenchmarkPoint, OperationalConstraints, ParetoFrontierEngine


def test_pareto_frontier_non_dominated_filtering():
    # Point A: Excellent quality, moderate latency, low cost
    p_a = BenchmarkPoint(
        config_id="config_A",
        framework="native",
        model="qwen_1.5b",
        retrieval_depth=3,
        concurrency=1,
        quality_score=0.90,
        throughput_rps=20.0,
        p95_latency_ms=100.0,
        energy_per_useful_answer_joules=15.0,
        cost_per_useful_answer_usd=0.001,
    )
    # Point B: Lower quality, slower latency, higher cost -> strictly dominated by A
    p_b = BenchmarkPoint(
        config_id="config_B",
        framework="langchain",
        model="qwen_1.5b",
        retrieval_depth=3,
        concurrency=1,
        quality_score=0.85,
        throughput_rps=15.0,
        p95_latency_ms=130.0,
        energy_per_useful_answer_joules=20.0,
        cost_per_useful_answer_usd=0.002,
    )
    # Point C: Slightly lower quality than A, but higher throughput and lower latency -> Pareto trade-off
    p_c = BenchmarkPoint(
        config_id="config_C",
        framework="native",
        model="qwen_0.5b",
        retrieval_depth=1,
        concurrency=4,
        quality_score=0.82,
        throughput_rps=40.0,
        p95_latency_ms=60.0,
        energy_per_useful_answer_joules=8.0,
        cost_per_useful_answer_usd=0.0005,
    )

    results = ParetoFrontierEngine.calculate_frontier([p_a, p_b, p_c])

    res_map = {p.config_id: p for p in results}
    assert res_map["config_A"].is_pareto_optimal is True
    assert res_map["config_C"].is_pareto_optimal is True
    assert res_map["config_B"].is_pareto_optimal is False
    assert "config_A" in res_map["config_B"].dominated_by


def test_pareto_operational_constraints():
    p_fast = BenchmarkPoint(
        config_id="fast_low_qual",
        framework="native",
        model="qwen_0.5b",
        retrieval_depth=1,
        concurrency=1,
        quality_score=0.60,
        throughput_rps=50.0,
        p95_latency_ms=50.0,
        energy_per_useful_answer_joules=5.0,
        cost_per_useful_answer_usd=0.0002,
    )
    p_good = BenchmarkPoint(
        config_id="good_qual",
        framework="native",
        model="qwen_1.5b",
        retrieval_depth=3,
        concurrency=1,
        quality_score=0.88,
        throughput_rps=25.0,
        p95_latency_ms=110.0,
        energy_per_useful_answer_joules=12.0,
        cost_per_useful_answer_usd=0.0008,
    )

    # Constraint: Must achieve quality >= 0.75
    constraints = OperationalConstraints(min_quality=0.75)
    results = ParetoFrontierEngine.calculate_frontier([p_fast, p_good], constraints=constraints)

    res_map = {p.config_id: p for p in results}
    assert res_map["fast_low_qual"].meets_constraints is False
    assert res_map["fast_low_qual"].is_pareto_optimal is False
    assert "Quality" in res_map["fast_low_qual"].rejection_reason

    assert res_map["good_qual"].meets_constraints is True
    assert res_map["good_qual"].is_pareto_optimal is True
