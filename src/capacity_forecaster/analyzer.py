from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .catalog import CRITICALITY_WEIGHT, Service
from .forecast import ForecastResult, forecast_breach
from .metrics import load_metric_history


@dataclass
class CapacityEntry:
    service: Service
    forecast: ForecastResult

    @property
    def status(self) -> str:
        if self.forecast.days_until_breach == 0:
            return "breached"
        if self.forecast.days_until_breach is None:
            return "no growth trend"
        return "at risk"

    def is_within(self, lookahead_days: int) -> bool:
        return self.forecast.days_until_breach is not None and self.forecast.days_until_breach <= lookahead_days

    @property
    def urgency_score(self) -> float:
        if self.forecast.days_until_breach is None:
            return 0.0
        weight = CRITICALITY_WEIGHT.get(self.service.criticality, 1)
        return round(weight * 100 / (self.forecast.days_until_breach + 1), 1)


def analyze(services: list[Service], metrics_dir: str | Path) -> list[CapacityEntry]:
    metrics_dir = Path(metrics_dir)
    entries = []
    for svc in services:
        points = load_metric_history(metrics_dir / svc.metric_file)
        forecast = forecast_breach(points, svc.threshold)
        entries.append(CapacityEntry(service=svc, forecast=forecast))
    return sorted(entries, key=lambda e: e.urgency_score, reverse=True)
