"""
RAGBench-X: Host Telemetry Collector (psutil)
Samples CPU utilization, process memory, and disk I/O at 1 Hz intervals (Prompt §14.3).
"""

from __future__ import annotations
import os
import time
import threading
from typing import List, Optional
import psutil

from benchmark.core.contracts.telemetry import HostSample


class HostCollector:
    """Threaded background host resource collector."""

    def __init__(self, run_id: str, sampling_interval_sec: float = 1.0):
        self.run_id = run_id
        self.sampling_interval_sec = sampling_interval_sec
        self.samples: List[HostSample] = []
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._process = psutil.Process(os.getpid())

    def start(self) -> None:
        """Starts background periodic sampling."""
        self.samples = []
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._sampling_loop, daemon=True)
        self._thread.start()

    def stop(self) -> List[HostSample]:
        """Stops collector and returns all collected samples."""
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        return list(self.samples)

    def _sampling_loop(self) -> None:
        # Prime psutil CPU calculation
        psutil.cpu_percent(interval=None)

        while not self._stop_event.is_set():
            try:
                cpu_total = psutil.cpu_percent(interval=None)
                cpu_times = psutil.cpu_times_percent(interval=None)
                mem_info = self._process.memory_info()
                sys_mem = psutil.virtual_memory()

                sample = HostSample(
                    run_id=self.run_id,
                    timestamp=time.time(),
                    cpu_percent_total=round(cpu_total, 2),
                    cpu_percent_user=round(getattr(cpu_times, "user", 0.0), 2),
                    cpu_percent_system=round(getattr(cpu_times, "system", 0.0), 2),
                    memory_rss_mb=round(mem_info.rss / (1024.0 * 1024.0), 2),
                    memory_vms_mb=round(mem_info.vms / (1024.0 * 1024.0), 2),
                    memory_percent=round(sys_mem.percent, 2),
                )
                self.samples.append(sample)
            except Exception:
                pass

            self._stop_event.wait(self.sampling_interval_sec)
