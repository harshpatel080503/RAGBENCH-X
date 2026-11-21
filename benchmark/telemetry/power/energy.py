"""
RAGBench-X: Numerical Energy Integrator & Power Accounting
Computes Joules consumed via trapezoidal integration of power samples (Prompt §14.5).
"""

from __future__ import annotations
from typing import List
from pydantic import BaseModel

from benchmark.core.contracts.telemetry import GPUSample, PowerSample


class EnergySummary(BaseModel):
    """Energy and efficiency metrics for a measured benchmark window."""
    total_duration_sec: float
    sample_count: int
    mean_power_watts: float
    peak_power_watts: float
    gross_energy_joules: float
    baseline_idle_watts: float
    baseline_adjusted_energy_joules: float
    joules_per_request: float
    joules_per_1k_tokens: float
    measurement_scope: str


class EnergyIntegrator:
    """Trapezoidal numerical integrator for power time series."""

    @classmethod
    def integrate(
        cls,
        samples: List[GPUSample],
        total_requests: int = 1,
        total_tokens: int = 0,
        baseline_idle_watts: float = 3.5,
        measurement_scope: str = "GPU_ONLY",
    ) -> EnergySummary:
        """
        Integrates power samples: E = sum((P_i + P_{i-1})/2 * delta_t).
        Calculates both Gross Energy and Baseline-Adjusted Net Energy.
        """
        if not samples:
            return EnergySummary(
                total_duration_sec=0.0,
                sample_count=0,
                mean_power_watts=0.0,
                peak_power_watts=0.0,
                gross_energy_joules=0.0,
                baseline_idle_watts=baseline_idle_watts,
                baseline_adjusted_energy_joules=0.0,
                joules_per_request=0.0,
                joules_per_1k_tokens=0.0,
                measurement_scope=measurement_scope,
            )

        if len(samples) == 1:
            power = samples[0].power_watts
            duration = 1.0
            gross_energy = power * duration
            adjusted = max(0.0, (power - baseline_idle_watts) * duration)
            return EnergySummary(
                total_duration_sec=duration,
                sample_count=1,
                mean_power_watts=power,
                peak_power_watts=power,
                gross_energy_joules=round(gross_energy, 2),
                baseline_idle_watts=baseline_idle_watts,
                baseline_adjusted_energy_joules=round(adjusted, 2),
                joules_per_request=round(gross_energy / max(1, total_requests), 2),
                joules_per_1k_tokens=round((gross_energy / max(1, total_tokens)) * 1000.0, 2),
                measurement_scope=measurement_scope,
            )

        # Trapezoidal numerical integration across chronological samples
        sorted_samples = sorted(samples, key=lambda s: s.timestamp)
        gross_joules = 0.0
        adjusted_joules = 0.0
        total_duration = sorted_samples[-1].timestamp - sorted_samples[0].timestamp

        for i in range(1, len(sorted_samples)):
            dt = sorted_samples[i].timestamp - sorted_samples[i - 1].timestamp
            if dt > 0:
                p_avg = (sorted_samples[i].power_watts + sorted_samples[i - 1].power_watts) / 2.0
                gross_joules += p_avg * dt
                adj_p = max(0.0, p_avg - baseline_idle_watts)
                adjusted_joules += adj_p * dt

        powers = [s.power_watts for s in sorted_samples]
        mean_p = sum(powers) / len(powers)
        peak_p = max(powers)

        reqs = max(1, total_requests)
        toks = max(1, total_tokens)

        return EnergySummary(
            total_duration_sec=round(total_duration, 2),
            sample_count=len(sorted_samples),
            mean_power_watts=round(mean_p, 2),
            peak_power_watts=round(peak_p, 2),
            gross_energy_joules=round(gross_joules, 2),
            baseline_idle_watts=round(baseline_idle_watts, 2),
            baseline_adjusted_energy_joules=round(adjusted_joules, 2),
            joules_per_request=round(gross_joules / reqs, 3),
            joules_per_1k_tokens=round((gross_joules / toks) * 1000.0, 3),
            measurement_scope=measurement_scope,
        )
