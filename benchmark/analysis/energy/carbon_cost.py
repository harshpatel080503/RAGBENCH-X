"""
RAGBench-X: Operational Carbon & Financial Cost Models
Calculates gCO2e emissions and dollar cost per request and useful answer (Prompt §15.7, §15.8).
"""

from __future__ import annotations
from pydantic import BaseModel


class SustainabilityMetrics(BaseModel):
    """Environmental and economic efficiency metrics."""
    carbon_emissions_gco2e: float
    carbon_per_request_gco2e: float
    carbon_per_1k_tokens_gco2e: float
    compute_cost_usd: float
    cost_per_request_usd: float
    cost_per_1k_tokens_usd: float
    quality_per_joule: float
    quality_per_cost: float


class CarbonCostModel:
    """Calculates carbon footprint and financial operational cost."""

    # Default parameters: India average grid intensity ~700 gCO2/kWh, Global ~475 gCO2/kWh, PUE ~1.2
    DEFAULT_GRID_INTENSITY_G_PER_KWH = 475.0
    DEFAULT_PUE = 1.2
    DEFAULT_GPU_HOURLY_COST_USD = 0.50
    DEFAULT_INPUT_TOKEN_PRICE_PER_1M = 0.15
    DEFAULT_OUTPUT_TOKEN_PRICE_PER_1M = 0.60

    @classmethod
    def calculate(
        cls,
        energy_joules: float,
        duration_sec: float,
        total_requests: int,
        input_tokens: int,
        output_tokens: int,
        quality_score: float = 1.0,
        grid_intensity_g_per_kwh: float = DEFAULT_GRID_INTENSITY_G_PER_KWH,
        pue: float = DEFAULT_PUE,
        gpu_hourly_cost_usd: float = DEFAULT_GPU_HOURLY_COST_USD,
    ) -> SustainabilityMetrics:
        """
        Computes carbon emissions and financial cost for a run.
        """
        # Carbon calculation: (Joules / 3.6e6 kWh) * intensity * PUE
        kwh = energy_joules / 3_600_000.0
        total_carbon_g = kwh * grid_intensity_g_per_kwh * pue

        # Compute cost calculation: (Duration / 3600) * GPU hourly rate
        compute_cost = (duration_sec / 3600.0) * gpu_hourly_cost_usd

        reqs = max(1, total_requests)
        tot_toks = max(1, input_tokens + output_tokens)

        carbon_per_req = total_carbon_g / reqs
        carbon_per_1k_toks = (total_carbon_g / tot_toks) * 1000.0

        cost_per_req = compute_cost / reqs
        cost_per_1k_toks = (compute_cost / tot_toks) * 1000.0

        # Quality efficiency ratios
        quality_per_joule = quality_score / max(0.001, energy_joules)
        quality_per_cost = quality_score / max(0.00001, compute_cost)

        return SustainabilityMetrics(
            carbon_emissions_gco2e=round(total_carbon_g, 4),
            carbon_per_request_gco2e=round(carbon_per_req, 5),
            carbon_per_1k_tokens_gco2e=round(carbon_per_1k_toks, 5),
            compute_cost_usd=round(compute_cost, 5),
            cost_per_request_usd=round(cost_per_req, 6),
            cost_per_1k_tokens_usd=round(cost_per_1k_toks, 6),
            quality_per_joule=round(quality_per_joule, 5),
            quality_per_cost=round(quality_per_cost, 2),
        )
