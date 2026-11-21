"""
RAGBench-X: Standard Telemetry & Provenance Contracts
Defines SpanRecord, HostSample, GPUSample, PowerSample, and RunManifest.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import uuid
import time


class SpanRecord(BaseModel):
    """Monotonic clock span for micro-level stage execution."""
    span_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str
    request_id: Optional[str] = None
    run_id: str
    span_name: str
    parent_span_id: Optional[str] = None
    start_ns: int
    end_ns: int
    duration_ms: float
    attributes: Dict[str, Any] = Field(default_factory=dict)


class HostSample(BaseModel):
    """1 Hz periodic sampling of host CPU, memory, and I/O via psutil."""
    sample_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    timestamp: float = Field(default_factory=time.time)
    cpu_percent_total: float = 0.0
    cpu_percent_user: float = 0.0
    cpu_percent_system: float = 0.0
    memory_rss_mb: float = 0.0
    memory_vms_mb: float = 0.0
    memory_percent: float = 0.0
    disk_read_bytes_sec: float = 0.0
    disk_write_bytes_sec: float = 0.0
    context_switches: int = 0


class GPUSample(BaseModel):
    """1 Hz periodic sampling of accelerator via NVML / nvidia-smi / DCGM."""
    sample_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    timestamp: float = Field(default_factory=time.time)
    device_id: int = 0
    device_name: str = "NVIDIA GPU"
    gpu_util_percent: float = 0.0
    memory_used_mb: float = 0.0
    memory_total_mb: float = 0.0
    memory_util_percent: float = 0.0
    power_watts: float = 0.0
    temperature_c: float = 0.0
    graphics_clock_mhz: float = 0.0
    memory_clock_mhz: float = 0.0
    throttle_reasons: Optional[str] = None
    measurement_source: str = "NVML"  # NVML, DCGM, SIMULATED, UNAVAILABLE


class PowerSample(BaseModel):
    """Discrete power measurement used for numerical energy integration."""
    sample_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    timestamp: float = Field(default_factory=time.time)
    power_watts: float
    delta_t_sec: float
    integrated_joules: float
    scope: str = "GPU_ONLY"  # GPU_ONLY, WHOLE_SYSTEM, ESTIMATED


class RunManifest(BaseModel):
    """
    Immutable reproducibility manifest recorded per benchmark execution.
    Guarantees Invariant C (Strict Reproducibility).
    """
    manifest_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    experiment_id: str
    experiment_name: str
    created_at_iso: str
    git_commit_sha: Optional[str] = None
    python_version: str
    platform_system: str
    platform_release: str
    torch_version: Optional[str] = None
    cuda_version: Optional[str] = None
    gpu_device_name: Optional[str] = None
    gpu_driver_version: Optional[str] = None
    
    # Dataset and corpus hashes
    dataset_name: str
    dataset_split: str
    corpus_sha256: str
    index_sha256: str
    embedding_model_name: str
    
    # Framework and model pinned configuration
    framework: str
    framework_version: str
    model_identifier: str
    model_revision: Optional[str] = None
    inference_endpoint: str
    serving_engine: str  # Ollama, vLLM, Mock, OpenAI
    
    # Experimental controls
    concurrency_level: int
    retrieval_top_k: int
    context_budget_tokens: int
    random_seed: int
    repetition_index: int
    warmup_requests_count: int
    measured_requests_count: int
    
    # Assumptions
    grid_carbon_intensity_g_per_kwh: float = 475.0
    pue_factor: float = 1.2
    gpu_hourly_cost_usd: float = 0.50
