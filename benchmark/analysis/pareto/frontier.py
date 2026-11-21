"""
RAGBench-X: Multi-Objective Pareto Frontier Engine
Calculates true non-dominated frontiers across Quality, Throughput, Latency, Energy & Cost (Prompt §17).
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class BenchmarkPoint(BaseModel):
    """Configuration candidate evaluated in Pareto multi-objective space."""
    config_id: str
    framework: str
    model: str
    retrieval_depth: int
    concurrency: int
    
    # Primary objectives
    quality_score: float = Field(..., description="Maximize: Token F1 or EM (0-1)")
    throughput_rps: float = Field(..., description="Maximize: Requests/sec")
    p95_latency_ms: float = Field(..., description="Minimize: Tail latency")
    energy_per_useful_answer_joules: float = Field(..., description="Minimize: Energy per correct answer")
    cost_per_useful_answer_usd: float = Field(..., description="Minimize: Dollar cost")
    
    # Metadata & state
    is_pareto_optimal: bool = False
    dominated_by: List[str] = Field(default_factory=list)
    meets_constraints: bool = True
    rejection_reason: Optional[str] = None


class OperationalConstraints(BaseModel):
    """SLO constraints for deployment filtering."""
    min_quality: Optional[float] = None
    max_p95_latency_ms: Optional[float] = None
    min_throughput_rps: Optional[float] = None
    max_energy_joules: Optional[float] = None
    max_cost_usd: Optional[float] = None


class ParetoFrontierEngine:
    """Computes true non-dominated Pareto sets without arbitrary weighted sums."""

    @classmethod
    def calculate_frontier(
        cls,
        points: List[BenchmarkPoint | Dict[str, Any]],
        constraints: Optional[OperationalConstraints] = None,
    ) -> List[BenchmarkPoint]:
        """
        Identifies non-dominated configurations.
        A dominates B iff A is >= B on all objectives and strictly > on at least one.
        """
        # Normalize dicts to BenchmarkPoint instances
        normalized_points = [
            BenchmarkPoint(**p) if isinstance(p, dict) else p
            for p in points
        ]

        # 1. Apply Operational Constraints Filter
        feasible_points: List[BenchmarkPoint] = []
        for p in normalized_points:
            meets = True
            reasons = []

            if constraints:
                if constraints.min_quality is not None and p.quality_score < constraints.min_quality:
                    meets = False
                    reasons.append(f"Quality ({p.quality_score}) < min ({constraints.min_quality})")
                if constraints.max_p95_latency_ms is not None and p.p95_latency_ms > constraints.max_p95_latency_ms:
                    meets = False
                    reasons.append(f"p95 Latency ({p.p95_latency_ms}ms) > max ({constraints.max_p95_latency_ms}ms)")
                if constraints.min_throughput_rps is not None and p.throughput_rps < constraints.min_throughput_rps:
                    meets = False
                    reasons.append(f"Throughput ({p.throughput_rps} rps) < min ({constraints.min_throughput_rps} rps)")
                if constraints.max_energy_joules is not None and p.energy_per_useful_answer_joules > constraints.max_energy_joules:
                    meets = False
                    reasons.append(f"Energy ({p.energy_per_useful_answer_joules} J) > max ({constraints.max_energy_joules} J)")
                if constraints.max_cost_usd is not None and p.cost_per_useful_answer_usd > constraints.max_cost_usd:
                    meets = False
                    reasons.append(f"Cost (${p.cost_per_useful_answer_usd}) > max (${constraints.max_cost_usd})")

            p.meets_constraints = meets
            if not meets:
                p.rejection_reason = "; ".join(reasons)
                p.is_pareto_optimal = False
            else:
                feasible_points.append(p)

        # 2. Non-Dominated Filtering among Feasible Candidates
        for p1 in feasible_points:
            p1.dominated_by = []
            is_dominated = False

            for p2 in feasible_points:
                if p1.config_id == p2.config_id:
                    continue

                # Check if p2 dominates p1:
                # Objectives to MAX: quality_score, throughput_rps
                # Objectives to MIN: p95_latency_ms, energy_per_useful_answer_joules, cost_per_useful_answer_usd
                better_or_equal = (
                    p2.quality_score >= p1.quality_score
                    and p2.throughput_rps >= p1.throughput_rps
                    and p2.p95_latency_ms <= p1.p95_latency_ms
                    and p2.energy_per_useful_answer_joules <= p1.energy_per_useful_answer_joules
                    and p2.cost_per_useful_answer_usd <= p1.cost_per_useful_answer_usd
                )

                strictly_better = (
                    p2.quality_score > p1.quality_score
                    or p2.throughput_rps > p1.throughput_rps
                    or p2.p95_latency_ms < p1.p95_latency_ms
                    or p2.energy_per_useful_answer_joules < p1.energy_per_useful_answer_joules
                    or p2.cost_per_useful_answer_usd < p1.cost_per_useful_answer_usd
                )

                if better_or_equal and strictly_better:
                    is_dominated = True
                    p1.dominated_by.append(p2.config_id)

            p1.is_pareto_optimal = not is_dominated

        return normalized_points
