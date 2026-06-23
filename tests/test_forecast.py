from datetime import date

from capacity_forecaster.forecast import forecast_breach, linear_fit
from capacity_forecaster.metrics import MetricPoint


def _points(start: str, values: list[float]) -> list[MetricPoint]:
    from datetime import timedelta

    start_day = date.fromisoformat(start)
    return [MetricPoint(day=start_day + timedelta(days=i), value=v) for i, v in enumerate(values)]


def test_linear_fit_recovers_exact_slope_and_intercept_on_perfectly_linear_data():
    points = _points("2026-01-01", [70.0, 72.0, 74.0])  # slope=2, intercept=70
    slope, intercept = linear_fit(points)
    assert slope == 2.0
    assert intercept == 70.0


def test_forecast_breach_projects_forward_for_rising_trend():
    points = _points("2026-01-01", [70.0, 72.0, 74.0])  # slope=2, intercept=70
    result = forecast_breach(points, threshold=80.0)
    # breach_offset = (80-70)/2 = 5 days from day0 -> 2026-01-06
    assert result.breach_day == date(2026, 1, 6)
    # latest sample is day offset 2 (2026-01-03) -> 5 - 2 = 3 days remaining
    assert result.days_until_breach == 3


def test_forecast_breach_returns_none_for_flat_or_declining_trend():
    points = _points("2026-01-01", [50.0, 49.5, 49.0])  # slope=-0.5
    result = forecast_breach(points, threshold=90.0)
    assert result.breach_day is None
    assert result.days_until_breach is None


def test_forecast_breach_returns_zero_days_when_already_over_threshold():
    points = _points("2026-01-01", [88.0, 89.0, 90.0])  # slope=1, intercept=88
    result = forecast_breach(points, threshold=89.5)
    assert result.days_until_breach == 0
    assert result.breach_day == points[-1].day
