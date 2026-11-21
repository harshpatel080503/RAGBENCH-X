"""
Unit tests for Statistical Engine and Framework Overhead Decomposition.
"""

import pytest
from benchmark.analysis.statistics.engine import StatisticalEngine, HypothesisTestResult
from benchmark.analysis.statistics.overhead import FrameworkOverheadAnalyzer


def test_statistical_engine_summary_and_bootstrap():
    values = [10.0, 12.0, 11.0, 15.0, 14.0, 13.0, 12.0, 11.0]
    summary = StatisticalEngine.calculate_summary(values, n_bootstrap=500)

    assert summary.sample_size == 8
    assert summary.mean == 12.25
    assert summary.median == 12.0
    assert summary.p50 == 12.0
    assert summary.ci_95_lower <= summary.mean <= summary.ci_95_upper


def test_paired_wilcoxon_and_holm_bonferroni():
    a = [100.0, 105.0, 110.0, 95.0, 120.0, 115.0, 105.0]
    b = [80.0, 85.0, 82.0, 78.0, 90.0, 88.0, 82.0]

    test_res = StatisticalEngine.paired_wilcoxon_test(a, b, comparison_name="LangChain vs Native")
    assert test_res.is_significant is True
    assert test_res.p_value < 0.05
    assert test_res.effect_size_cohens_d > 0.8  # Large effect size
    assert test_res.effect_size_interpretation == "large"

    # Multi-comparison correction test
    results = [
        HypothesisTestResult(
            test_name="Test", comparison="C1", statistic=1.0, p_value=0.01,
            adjusted_p_value=0.01, is_significant=True, effect_size_cohens_d=0.5, effect_size_interpretation="medium"
        ),
        HypothesisTestResult(
            test_name="Test", comparison="C2", statistic=1.0, p_value=0.04,
            adjusted_p_value=0.04, is_significant=True, effect_size_cohens_d=0.2, effect_size_interpretation="small"
        ),
    ]
    adjusted = StatisticalEngine.apply_holm_bonferroni(results)
    assert len(adjusted) == 2
    # Holm step-down: smallest p-val multiplied by m=2 -> 0.01*2 = 0.02
    assert adjusted[0].adjusted_p_value == 0.02


def test_framework_overhead_decomposition():
    native = {
        "orchestration_in_ms": 0.5,
        "prompt_build_ms": 0.5,
        "orchestration_out_ms": 0.5,
        "end_to_end_latency_ms": 100.0,
    }
    lc = {
        "orchestration_in_ms": 3.0,
        "prompt_build_ms": 2.5,
        "orchestration_out_ms": 1.5,
        "end_to_end_latency_ms": 107.0,
    }
    breakdown = FrameworkOverheadAnalyzer.decompose(
        native_timings=native,
        framework_timings=lc,
        framework_name="langchain",
    )
    # in: 3 - 0.5 = 2.5; prompt: 2.5 - 0.5 = 2.0; out: 1.5 - 0.5 = 1.0 -> total 5.5ms
    assert breakdown.total_overhead_ms == 5.5
    assert breakdown.overhead_percentage_of_e2e > 0.0
