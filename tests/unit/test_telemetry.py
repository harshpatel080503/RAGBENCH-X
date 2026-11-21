"""
Unit tests for Phase 6 Telemetry: Tracing, Host/GPU metrics, Energy & Carbon.
"""

import pytest
import time
from benchmark.telemetry.tracing.tracer import RequestTracer
from benchmark.telemetry.host.collector import HostCollector
from benchmark.telemetry.gpu.collector import GPUCollector
from benchmark.telemetry.power.energy import EnergyIntegrator
from benchmark.analysis.energy.carbon_cost import CarbonCostModel
from benchmark.core.contracts.telemetry import GPUSample


def test_request_tracer_hierarchical_spans():
    tracer = RequestTracer(trace_id="trc_test_01", run_id="run_01", request_id="req_01")

    with tracer.start_span("outer_pipeline"):
        time.sleep(0.01)
        with tracer.start_span("inner_retrieval"):
            time.sleep(0.005)

    assert len(tracer.spans) == 2
    inner = [s for s in tracer.spans if s.span_name == "inner_retrieval"][0]
    outer = [s for s in tracer.spans if s.span_name == "outer_pipeline"][0]

    assert inner.parent_span_id == outer.span_id
    assert outer.duration_ms >= inner.duration_ms
    assert tracer.get_span_duration("inner_retrieval") > 0.0


def test_host_collector_sampling():
    collector = HostCollector(run_id="run_host_test", sampling_interval_sec=0.1)
    collector.start()
    time.sleep(0.25)
    samples = collector.stop()

    assert len(samples) >= 1
    s = samples[0]
    assert s.cpu_percent_total >= 0.0
    assert s.memory_rss_mb > 0.0
    assert s.memory_percent > 0.0


def test_gpu_collector_instantaneous_sample():
    collector = GPUCollector(run_id="run_gpu_test")
    sample = collector.sample_now()

    assert sample.device_name is not None
    assert sample.power_watts >= 0.0
    assert sample.temperature_c >= 0.0
    assert sample.memory_total_mb > 0.0


def test_energy_integrator_trapezoidal_math():
    # 3 samples over 2 seconds:
    # t=0, P=20W
    # t=1, P=30W -> interval 1: avg(20,30)*1 = 25 J
    # t=2, P=10W -> interval 2: avg(30,10)*1 = 20 J
    # Total Gross Energy = 25 + 20 = 45 Joules
    # Baseline idle = 5W:
    # interval 1 adj: (25 - 5) * 1 = 20 J
    # interval 2 adj: (20 - 5) * 1 = 15 J
    # Total Adjusted Energy = 20 + 15 = 35 Joules
    samples = [
        GPUSample(run_id="r1", timestamp=100.0, power_watts=20.0),
        GPUSample(run_id="r1", timestamp=101.0, power_watts=30.0),
        GPUSample(run_id="r1", timestamp=102.0, power_watts=10.0),
    ]

    summary = EnergyIntegrator.integrate(
        samples=samples,
        total_requests=2,
        total_tokens=100,
        baseline_idle_watts=5.0,
    )

    assert summary.total_duration_sec == 2.0
    assert summary.gross_energy_joules == 45.0
    assert summary.baseline_adjusted_energy_joules == 35.0
    assert summary.joules_per_request == 22.5
    assert summary.joules_per_1k_tokens == 450.0


def test_carbon_and_cost_model():
    # 3.6e6 Joules = 1 kWh
    # At 475 gCO2e/kWh and PUE 1.2:
    # 1 kWh * 475 * 1.2 = 570 gCO2e
    metrics = CarbonCostModel.calculate(
        energy_joules=3_600_000.0,
        duration_sec=3600.0,  # 1 hour
        total_requests=100,
        input_tokens=1000,
        output_tokens=1000,
        gpu_hourly_cost_usd=0.50,
        grid_intensity_g_per_kwh=475.0,
        pue=1.2,
    )

    assert abs(metrics.carbon_emissions_gco2e - 570.0) < 0.01
    assert metrics.compute_cost_usd == 0.50
    assert metrics.cost_per_request_usd == 0.005
