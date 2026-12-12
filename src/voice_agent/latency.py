"""Đo và tổng hợp độ trễ từ lúc người dùng dứt lời đến khi bot bắt đầu nói."""

from __future__ import annotations

import json
import math
from collections.abc import Iterable
from pathlib import Path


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
