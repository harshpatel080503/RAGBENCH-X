"""
RAGBench-X: Microsecond Monotonic Request Span Tracer
Captures execution spans across adapter and retrieval boundaries (Prompt §14.1).
"""

from __future__ import annotations
import time
from typing import Any, Dict, List, Optional
from contextlib import contextmanager

from benchmark.core.contracts.telemetry import SpanRecord


class RequestTracer:
    """In-memory monotonic tracer capturing hierarchical stage spans."""

    def __init__(self, trace_id: str, run_id: str, request_id: Optional[str] = None):
        self.trace_id = trace_id
        self.run_id = run_id
        self.request_id = request_id
        self.spans: List[SpanRecord] = []
        self._active_stack: List[Dict[str, Any]] = []

    @contextmanager
    def start_span(self, span_name: str, attributes: Optional[Dict[str, Any]] = None):
        """Context manager for tracing a named execution span."""
        parent_id = self._active_stack[-1]["span_id"] if self._active_stack else None
        span_dict = {
            "span_name": span_name,
            "span_id": f"span_{len(self.spans) + 1}",
            "parent_id": parent_id,
            "start_ns": time.perf_counter_ns(),
            "attributes": attributes or {},
        }
        self._active_stack.append(span_dict)

        try:
            yield span_dict
        finally:
            end_ns = time.perf_counter_ns()
            popped = self._active_stack.pop()
            duration_ms = (end_ns - popped["start_ns"]) / 1_000_000.0

            record = SpanRecord(
                span_id=popped["span_id"],
                trace_id=self.trace_id,
                request_id=self.request_id,
                run_id=self.run_id,
                span_name=popped["span_name"],
                parent_span_id=popped["parent_id"],
                start_ns=popped["start_ns"],
                end_ns=end_ns,
                duration_ms=round(duration_ms, 3),
                attributes=popped["attributes"],
            )
            self.spans.append(record)

    def get_span_duration(self, span_name: str) -> float:
        """Returns the total duration in ms for a named span."""
        matches = [s.duration_ms for s in self.spans if s.span_name == span_name]
        return sum(matches)
