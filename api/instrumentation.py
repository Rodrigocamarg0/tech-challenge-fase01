from __future__ import annotations

import threading
import time
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class MetricsCollector:
    total_requests: int = 0
    total_latency_ms: float = 0.0
    per_path_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    lock: threading.Lock = field(default_factory=threading.Lock)

    def record(self, path: str, latency_ms: float) -> None:
        with self.lock:
            self.total_requests += 1
            self.total_latency_ms += latency_ms
            self.per_path_counts[path] += 1

    def snapshot(self) -> dict[str, float | int | dict[str, int]]:
        with self.lock:
            return {
                "total_requests": self.total_requests,
                "total_latency_ms": round(self.total_latency_ms, 2),
                "average_latency_ms": round(
                    self.total_latency_ms / self.total_requests, 2
                )
                if self.total_requests
                else 0.0,
                "per_path_counts": dict(self.per_path_counts),
            }

    def prom_text(self) -> str:
        snap = self.snapshot()
        lines = [
            "# HELP api_requests_total Total API requests",
            "# TYPE api_requests_total counter",
            f"api_requests_total {snap['total_requests']}",
            "# HELP api_request_latency_ms Average request latency in ms",
            "# TYPE api_request_latency_ms gauge",
            f"api_request_latency_ms {snap['average_latency_ms']}",
        ]
        lines.append("# HELP api_requests_per_path Total requests per path")
        lines.append("# TYPE api_requests_per_path counter")
        for path, count in snap["per_path_counts"].items():
            lines.append(f'api_requests_per_path{{path="{path}"}} {count}')
        return "\n".join(lines)


metrics = MetricsCollector()
