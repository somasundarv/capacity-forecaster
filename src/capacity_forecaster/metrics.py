from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


@dataclass
class MetricPoint:
    day: date
    value: float


def load_metric_history(path: str | Path) -> list[MetricPoint]:
    """Read a 'date,value' CSV (one sample per day) into sorted MetricPoints."""
    points = []
    with Path(path).open(newline="") as f:
        for row in csv.DictReader(f):
            points.append(
                MetricPoint(day=datetime.strptime(row["date"], "%Y-%m-%d").date(), value=float(row["value"]))
            )
    return sorted(points, key=lambda p: p.day)
