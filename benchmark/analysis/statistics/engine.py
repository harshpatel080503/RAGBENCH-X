"""
RAGBench-X: Statistical Analysis Engine
Computes bootstrap confidence intervals, Wilcoxon signed-rank tests, and Holm corrections (Prompt §16).
"""

from __future__ import annotations
import numpy as np
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field


class MetricSummary(BaseModel):
    """Statistical summary of a measured variable."""
    sample_size: int
    mean: float
    median: float
    std_dev: float
    p50: float
    p95: float
    p99: float
    ci_95_lower: float
    ci_95_upper: float


class HypothesisTestResult(BaseModel):
    """Output of a paired comparison test."""
    test_name: str
    comparison: str
    statistic: float
    p_value: float
    adjusted_p_value: float
    is_significant: bool
    effect_size_cohens_d: float
    effect_size_interpretation: str


class StatisticalEngine:
    """Scientific statistical analysis engine for benchmark metrics."""

    @classmethod
    def calculate_summary(cls, values: List[float], n_bootstrap: int = 1000, random_seed: int = 42) -> MetricSummary:
        """Computes summary statistics and 95% bootstrap confidence intervals."""
        arr = np.array(values, dtype=np.float64)
        if len(arr) == 0:
            return MetricSummary(
                sample_size=0, mean=0.0, median=0.0, std_dev=0.0,
                p50=0.0, p95=0.0, p99=0.0, ci_95_lower=0.0, ci_95_upper=0.0
            )

        mean_val = float(np.mean(arr))
        median_val = float(np.median(arr))
        std_val = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0

        p50 = float(np.percentile(arr, 50))
        p95 = float(np.percentile(arr, 95))
        p99 = float(np.percentile(arr, 99))

        # Percentile Bootstrap for 95% CI
        if len(arr) >= 3:
            rng = np.random.default_rng(random_seed)
            boot_means = []
            for _ in range(n_bootstrap):
                sample = rng.choice(arr, size=len(arr), replace=True)
                boot_means.append(np.mean(sample))
            ci_lower = float(np.percentile(boot_means, 2.5))
            ci_upper = float(np.percentile(boot_means, 97.5))
        else:
            ci_lower = mean_val
            ci_upper = mean_val

        return MetricSummary(
            sample_size=len(arr),
            mean=round(mean_val, 3),
            median=round(median_val, 3),
            std_dev=round(std_val, 3),
            p50=round(p50, 3),
            p95=round(p95, 3),
            p99=round(p99, 3),
            ci_95_lower=round(ci_lower, 3),
            ci_95_upper=round(ci_upper, 3),
        )

    @classmethod
    def paired_wilcoxon_test(cls, a_values: List[float], b_values: List[float], comparison_name: str = "A vs B") -> HypothesisTestResult:
        """Executes paired Wilcoxon signed-rank test and computes Cohen's d."""
        from scipy.stats import wilcoxon

        diffs = np.array(a_values) - np.array(b_values)
        # Drop exact ties
        non_zero = diffs[diffs != 0]

        if len(non_zero) < 5:
            # Fallback if sample too small
            mean_d = float(np.mean(diffs)) if len(diffs) > 0 else 0.0
            return HypothesisTestResult(
                test_name="Wilcoxon Signed-Rank",
                comparison=comparison_name,
                statistic=0.0,
                p_value=1.0,
                adjusted_p_value=1.0,
                is_significant=False,
                effect_size_cohens_d=0.0,
                effect_size_interpretation="Insufficient non-zero pairs",
            )

        stat, p_val = wilcoxon(a_values, b_values)

        # Cohen's d for paired differences
        std_d = np.std(diffs, ddof=1)
        d_val = float(np.mean(diffs) / std_d) if std_d > 0 else 0.0

        # Interpretation
        abs_d = abs(d_val)
        if abs_d < 0.2:
            interp = "negligible"
        elif abs_d < 0.5:
            interp = "small"
        elif abs_d < 0.8:
            interp = "medium"
        else:
            interp = "large"

        return HypothesisTestResult(
            test_name="Wilcoxon Signed-Rank",
            comparison=comparison_name,
            statistic=round(float(stat), 3),
            p_value=round(float(p_val), 5),
            adjusted_p_value=round(float(p_val), 5),  # Adjusted post-hoc
            is_significant=p_val < 0.05,
            effect_size_cohens_d=round(d_val, 3),
            effect_size_interpretation=interp,
        )

    @classmethod
    def apply_holm_bonferroni(cls, test_results: List[HypothesisTestResult]) -> List[HypothesisTestResult]:
        """Controls Family-Wise Error Rate (FWER) using Holm-Bonferroni step-down correction."""
        if not test_results:
            return []

        # Sort by raw p-value ascending
        indexed = sorted(enumerate(test_results), key=lambda x: x[1].p_value)
        m = len(test_results)

        adjusted = [None] * m
        for rank, (orig_idx, res) in enumerate(indexed):
            # Holm multiplier: (m - rank)
            adj_p = min(1.0, res.p_value * (m - rank))
            # Monotonicity enforcement
            if rank > 0 and adj_p < adjusted[indexed[rank - 1][0]].adjusted_p_value:
                adj_p = adjusted[indexed[rank - 1][0]].adjusted_p_value

            updated = HypothesisTestResult(
                test_name=res.test_name,
                comparison=res.comparison,
                statistic=res.statistic,
                p_value=res.p_value,
                adjusted_p_value=round(adj_p, 5),
                is_significant=adj_p < 0.05,
                effect_size_cohens_d=res.effect_size_cohens_d,
                effect_size_interpretation=res.effect_size_interpretation,
            )
            adjusted[orig_idx] = updated

        return adjusted
