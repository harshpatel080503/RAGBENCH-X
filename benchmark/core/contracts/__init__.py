"""
RAGBench-X: Contracts Package
Exposes core data contracts for request, response, and telemetry.
"""

from benchmark.core.contracts.request import (
    BenchmarkRequest,
    TaskType,
    RetrievalConfig,
    GenerationConfig,
    TraceContext,
    ReplayChunk,
    EvaluatorMetadata,
)
from benchmark.core.contracts.response import (
    BenchmarkResponse,
    ResponseStatus,
    Citation,
    StageTimings,
)
from benchmark.core.contracts.telemetry import (
    SpanRecord,
    HostSample,
    GPUSample,
    PowerSample,
    RunManifest,
)

__all__ = [
    "BenchmarkRequest",
    "TaskType",
    "RetrievalConfig",
    "GenerationConfig",
    "TraceContext",
    "ReplayChunk",
    "EvaluatorMetadata",
    "BenchmarkResponse",
    "ResponseStatus",
    "Citation",
    "StageTimings",
    "SpanRecord",
    "HostSample",
    "GPUSample",
    "PowerSample",
    "RunManifest",
]
