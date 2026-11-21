"""
RAGBench-X: Framework Overhead Decomposition Analysis
Quantifies framework abstraction latency minus Native baseline (Prompt §16.1).
"""

from __future__ import annotations
from typing import Dict, List
from pydantic import BaseModel


class OverheadBreakdown(BaseModel):
    framework: str
    total_overhead_ms: float
    orchestration_in_overhead_ms: float
    prompt_build_overhead_ms: float
    orchestration_out_overhead_ms: float
    overhead_percentage_of_e2e: float


class FrameworkOverheadAnalyzer:
    """Decomposes framework latency differences against Native baseline."""

    @classmethod
    def decompose(
        cls,
        native_timings: Dict[str, float],
        framework_timings: Dict[str, float],
        framework_name: str,
    ) -> OverheadBreakdown:
        """
        Calculates overhead delta across individual orchestration stages.
        """
        orch_in_delta = max(0.0, framework_timings.get("orchestration_in_ms", 0.0) - native_timings.get("orchestration_in_ms", 0.0))
        prompt_delta = max(0.0, framework_timings.get("prompt_build_ms", 0.0) - native_timings.get("prompt_build_ms", 0.0))
        orch_out_delta = max(0.0, framework_timings.get("orchestration_out_ms", 0.0) - native_timings.get("orchestration_out_ms", 0.0))

        total_overhead = orch_in_delta + prompt_delta + orch_out_delta
        e2e = max(0.001, framework_timings.get("end_to_end_latency_ms", 1.0))
        pct = (total_overhead / e2e) * 100.0

        return OverheadBreakdown(
            framework=framework_name,
            total_overhead_ms=round(total_overhead, 3),
            orchestration_in_overhead_ms=round(orch_in_delta, 3),
            prompt_build_overhead_ms=round(prompt_delta, 3),
            orchestration_out_overhead_ms=round(orch_out_delta, 3),
            overhead_percentage_of_e2e=round(pct, 2),
        )
