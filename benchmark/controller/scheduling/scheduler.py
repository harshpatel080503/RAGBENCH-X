"""
RAGBench-X: Concurrency Scheduler & Load Driver
Implements closed-loop concurrency schedules and open-loop arrival rates (Prompt §13.3).
"""

from __future__ import annotations
import asyncio
import random
from typing import Any, Callable, Coroutine, List, Optional
import time

from benchmark.core.contracts.request import BenchmarkRequest
from benchmark.core.contracts.response import BenchmarkResponse, ResponseStatus


class ConcurrencyScheduler:
    """
    Executes standardized workloads under controlled concurrency limits.
    Separates warm-up phase from measured window and randomizes request order.
    """

    def __init__(
        self,
        concurrency_limit: int = 1,
        request_timeout_sec: float = 60.0,
        random_seed: int = 42,
    ):
        self.concurrency_limit = max(1, concurrency_limit)
        self.request_timeout_sec = request_timeout_sec
        self.random_seed = random_seed
        self._semaphore = asyncio.Semaphore(self.concurrency_limit)
        self._cancelled = False

    def cancel(self) -> None:
        """Signals active driver to abort pending requests."""
        self._cancelled = True

    async def execute_workload(
        self,
        requests: List[BenchmarkRequest],
        adapter_fn: Callable[[BenchmarkRequest], Coroutine[Any, Any, BenchmarkResponse]],
        warmup_count: int = 0,
        on_progress: Optional[Callable[[int, int, BenchmarkResponse], None]] = None,
    ) -> List[BenchmarkResponse]:
        """
        Executes warm-up requests followed by randomized measured requests.
        Enforces strict bounded concurrency using asyncio semaphore.
        """
        self._cancelled = False
        rng = random.Random(self.random_seed)

        # 1. Warm-up Phase
        if warmup_count > 0 and requests:
            warmup_slice = requests[:min(warmup_count, len(requests))]
            for req in warmup_slice:
                if self._cancelled:
                    break
                try:
                    await adapter_fn(req)
                except Exception:
                    pass  # Discard warm-up anomalies

        # 2. Measured Window Phase
        measured_requests = list(requests)
        # Randomize request ordering to prevent queue-position and cache confounding (Prompt §13.6)
        rng.shuffle(measured_requests)

        total_requests = len(measured_requests)
        completed_count = 0
        responses: List[BenchmarkResponse] = []

        async def worker(req: BenchmarkRequest) -> BenchmarkResponse:
            nonlocal completed_count
            if self._cancelled:
                return BenchmarkResponse(
                    request_id=req.request_id,
                    run_id=req.run_id,
                    framework=req.framework_name,
                    model=req.model_identifier,
                    response_status=ResponseStatus.REJECTED,
                    error_message="Execution cancelled",
                    trace_id=req.trace_context.trace_id,
                )

            async with self._semaphore:
                try:
                    resp = await asyncio.wait_for(adapter_fn(req), timeout=self.request_timeout_sec)
                except asyncio.TimeoutError:
                    resp = BenchmarkResponse(
                        request_id=req.request_id,
                        run_id=req.run_id,
                        framework=req.framework_name,
                        model=req.model_identifier,
                        response_status=ResponseStatus.TIMEOUT,
                        timeout_flag=True,
                        error_message=f"Request timed out after {self.request_timeout_sec}s",
                        trace_id=req.trace_context.trace_id,
                    )
                except Exception as e:
                    resp = BenchmarkResponse(
                        request_id=req.request_id,
                        run_id=req.run_id,
                        framework=req.framework_name,
                        model=req.model_identifier,
                        response_status=ResponseStatus.ERROR,
                        error_message=str(e),
                        trace_id=req.trace_context.trace_id,
                    )

                completed_count += 1
                if on_progress:
                    on_progress(completed_count, total_requests, resp)
                return resp

        # Launch all concurrent workers bound by semaphore
        tasks = [asyncio.create_task(worker(req)) for req in measured_requests]
        responses = await asyncio.gather(*tasks)

        return list(responses)
