"""
RAGBench-X: Pre-Flight Feasibility & Matrix Estimator
Estimates workload runtime, token counts, and GPU memory safety before launching.
Prevents combinatorial explosion (Prompt §13.7).
"""

from __future__ import annotations
from typing import Any, Dict, List
from pydantic import BaseModel, Field

from benchmark.controller.manifests.config import ExperimentConfig


class MatrixEstimation(BaseModel):
    """Detailed calculation of workload scale and resource requirements."""
    total_combinations: int
    total_runs: int
    total_warmup_requests: int
    total_measured_requests: int
    total_requests: int
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_total_tokens: int
    estimated_runtime_seconds: float
    estimated_runtime_minutes: float
    estimated_gpu_energy_joules: float
    estimated_cost_usd: float
    safety_warnings: List[str] = Field(default_factory=list)
    is_safe_to_execute_locally: bool = True


class WorkloadEstimator:
    """Pre-flight resource and runtime estimator."""

    # Heuristic constants for local GPU (GTX 1650 Ti: ~50W max, ~15-25 tokens/s on small models)
    TYPICAL_TOKENS_PER_SEC = 20.0
    AVERAGE_INPUT_TOKENS_PER_CHUNK = 250
    AVERAGE_QUERY_TOKENS = 30
    AVERAGE_OUTPUT_TOKENS = 120
    AVERAGE_POWER_WATTS = 25.0
    GPU_HOURLY_RATE_USD = 0.50
    LOCAL_VRAM_LIMIT_MB = 4096.0

    @classmethod
    def estimate(cls, config: ExperimentConfig) -> MatrixEstimation:
        """Computes workload estimates and safety checks."""
        num_frameworks = len(config.matrix.frameworks)
        num_models = len(config.matrix.models)
        num_depths = len(config.matrix.retrieval_depths)
        num_concurrencies = len(config.matrix.concurrency_levels)
        repetitions = config.matrix.repetitions
        sample_size = config.workload.sample_size
        warmup = config.matrix.warmup_requests

        # Number of unique parameter configurations
        combinations = num_frameworks * num_models * num_depths * num_concurrencies
        total_runs = combinations * repetitions
        
        warmup_reqs_total = total_runs * warmup
        measured_reqs_total = total_runs * sample_size
        total_requests = warmup_reqs_total + measured_reqs_total

        # Token estimations based on average retrieval depth
        avg_depth = sum(config.matrix.retrieval_depths) / max(1, num_depths)
        input_tokens_per_req = cls.AVERAGE_QUERY_TOKENS + (avg_depth * cls.AVERAGE_INPUT_TOKENS_PER_CHUNK)
        output_tokens_per_req = cls.AVERAGE_OUTPUT_TOKENS

        total_input_tokens = int(total_requests * input_tokens_per_req)
        total_output_tokens = int(total_requests * output_tokens_per_req)
        total_tokens = total_input_tokens + total_output_tokens

        # Estimated generation latency
        # Parallel concurrency reduces wall time up to hardware saturation
        avg_concurrency = sum(config.matrix.concurrency_levels) / max(1, num_concurrencies)
        effective_throughput = cls.TYPICAL_TOKENS_PER_SEC * min(avg_concurrency, 4.0)  # GTX 1650 Ti saturates around 2-4 workers
        
        estimated_sec = total_output_tokens / max(1.0, effective_throughput)
        # Add retrieval and network overhead (~30ms per request)
        estimated_sec += total_requests * 0.03

        estimated_minutes = estimated_sec / 60.0
        estimated_energy = (estimated_sec) * cls.AVERAGE_POWER_WATTS
        estimated_cost = (estimated_sec / 3600.0) * cls.GPU_HOURLY_RATE_USD

        # Safety checks
        warnings: List[str] = []
        is_safe = True

        if total_requests > 5000:
            warnings.append(
                f"High request count ({total_requests} reqs). Consider staged screening first."
            )

        if estimated_minutes > 60.0:
            warnings.append(
                f"Estimated runtime ({estimated_minutes:.1f} mins) exceeds 1 hour. Batch or distribute via HPC."
            )

        # Check for model size exceeding 4GB VRAM
        for model in config.matrix.models:
            model_lower = model.lower()
            if any(tag in model_lower for tag in ["7b", "8b", "14b", "20b", "70b"]):
                warnings.append(
                    f"Model '{model}' likely exceeds local 4GB VRAM. Requires CPU offload or Sheshnag HPC (Profile C)."
                )
                if not any(tag in model_lower for tag in ["0.5b", "1b", "1.5b", "2b", "mock"]):
                    is_safe = False

        if any(c > 16 for c in config.matrix.concurrency_levels):
            warnings.append(
                "Concurrency > 16 may cause severe memory pressure or OOM on local 4GB GPU."
            )

        return MatrixEstimation(
            total_combinations=combinations,
            total_runs=total_runs,
            total_warmup_requests=warmup_reqs_total,
            total_measured_requests=measured_reqs_total,
            total_requests=total_requests,
            estimated_input_tokens=total_input_tokens,
            estimated_output_tokens=total_output_tokens,
            estimated_total_tokens=total_tokens,
            estimated_runtime_seconds=round(estimated_sec, 2),
            estimated_runtime_minutes=round(estimated_minutes, 2),
            estimated_gpu_energy_joules=round(estimated_energy, 2),
            estimated_cost_usd=round(estimated_cost, 4),
            safety_warnings=warnings,
            is_safe_to_execute_locally=is_safe,
        )
