from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .metrics import MetricPoint


@dataclass
class ForecastResult:
    slope_per_day: float
    latest_value: float
    latest_day: date
    breach_day: date | None
    days_until_breach: int | None


def _day_offsets(points: list[MetricPoint]) -> list[int]:
    first = points[0].day
    return [(p.day - first).days for p in points]


def linear_fit(points: list[MetricPoint]) -> tuple[float, float]:
    """Ordinary least squares fit: value = slope * days_since_first_point + intercept."""
    xs = _day_offsets(points)
    ys = [p.value for p in points]
    n = len(points)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = sum((x - mean_x) ** 2 for x in xs)
    slope = numerator / denominator if denominator else 0.0
    intercept = mean_y - slope * mean_x
    return slope, intercept


def forecast_breach(points: list[MetricPoint], threshold: float) -> ForecastResult:
    """Fit a linear trend and project forward to the day the metric crosses `threshold`.

    Already over threshold -> 0 days. Flat or declining trend -> no breach forecast
    (None). Otherwise -> the projected breach date and days remaining from the
    latest observed sample.
    """
    slope, intercept = linear_fit(points)
    first_day = points[0].day
    latest_day = points[-1].day
    latest_offset = (latest_day - first_day).days
    latest_value = slope * latest_offset + intercept

    if latest_value >= threshold:
        return ForecastResult(slope, latest_value, latest_day, latest_day, 0)

    if slope <= 0:
        return ForecastResult(slope, latest_value, latest_day, None, None)

    breach_offset = (threshold - intercept) / slope
    breach_day = first_day + timedelta(days=round(breach_offset))
    days_until_breach = (breach_day - latest_day).days
    return ForecastResult(slope, latest_value, latest_day, breach_day, days_until_breach)
