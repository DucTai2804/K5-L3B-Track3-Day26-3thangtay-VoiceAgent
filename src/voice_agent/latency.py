"""Đo và tổng hợp độ trễ từ lúc người dùng dứt lời đến khi bot bắt đầu nói."""

from __future__ import annotations

import json
import math
from collections import deque
from collections.abc import Callable, Iterable
from pathlib import Path


class LatencyTracker:
    """Ghép mốc dừng lời của user với mốc bắt đầu nói tiếp theo của bot."""

    def __init__(self, on_measurement: Callable[[dict[str, float]], None] | None = None):
        self._pending_user_stops: deque[float] = deque()
        self._on_measurement = on_measurement

    def user_stopped(self, timestamp: float) -> None:
        """Lưu thời gian đơn điệu (giây) khi user kết thúc một lượt nói."""
        if math.isfinite(timestamp):
            self._pending_user_stops.append(timestamp)

    def bot_started(self, timestamp: float) -> float | None:
        """Ghép với lượt đang chờ, trả latency giây hoặc None nếu không có lượt."""
        if not self._pending_user_stops or not math.isfinite(timestamp):
            return None

        user_stopped_at = self._pending_user_stops.popleft()
        latency = timestamp - user_stopped_at
        if latency < 0:
            return None

        measurement = {
            "user_stopped_monotonic": user_stopped_at,
            "bot_started_monotonic": timestamp,
            "latency_seconds": latency,
        }
        if self._on_measurement:
            self._on_measurement(measurement)
        return latency


def load_latency_samples(paths: Iterable[Path]) -> list[float]:
    """Đọc latency_seconds từ các dòng role=latency; bỏ qua dòng khác hoặc giá trị sai."""
    samples: list[float] = []
    for path in paths:
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: JSON không hợp lệ") from exc
            if not isinstance(row, dict) or row.get("role") != "latency":
                continue
            try:
                value = float(row["latency_seconds"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(value) and value >= 0:
                samples.append(value)
    return samples


def summarize_latencies(samples: Iterable[float]) -> dict[str, float | int] | None:
    """Tính trung bình và p90 theo nearest-rank; trả None nếu chưa có lượt đo."""
    values = sorted(value for value in samples if math.isfinite(value) and value >= 0)
    if not values:
        return None
    p90_index = math.ceil(0.9 * len(values)) - 1
    return {
        "count": len(values),
        "average_seconds": sum(values) / len(values),
        "p90_seconds": values[p90_index],
    }
