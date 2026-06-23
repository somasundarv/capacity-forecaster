from __future__ import annotations

from rich.console import Console
from rich.table import Table

from .analyzer import CapacityEntry

_STATUS_STYLE = {"breached": "red", "at risk": "yellow", "no growth trend": "green"}


def render_table(entries: list[CapacityEntry], lookahead_days: int) -> None:
    table = Table(title=f"Capacity Forecast (lookahead {lookahead_days}d)")
    table.add_column("Service")
    table.add_column("Criticality")
    table.add_column("Owner")
    table.add_column("Current")
    table.add_column("Threshold")
    table.add_column("Trend/day")
    table.add_column("Breach date")
    table.add_column("Days left")
    table.add_column("Status")
    table.add_column("Urgency", justify="right")

    for e in entries:
        f = e.forecast
        style = _STATUS_STYLE.get(e.status, "white")
        table.add_row(
            e.service.name,
            e.service.criticality,
            e.service.owner,
            f"{f.latest_value:.1f}{e.service.unit}",
            f"{e.service.threshold:.1f}{e.service.unit}",
            f"{f.slope_per_day:+.2f}{e.service.unit}",
            f.breach_day.isoformat() if f.breach_day else "-",
            str(f.days_until_breach) if f.days_until_breach is not None else "-",
            f"[{style}]{e.status}[/{style}]",
            str(e.urgency_score),
        )
    Console().print(table)


def render_markdown(entries: list[CapacityEntry]) -> str:
    lines = [
        "| Service | Criticality | Owner | Current | Threshold | Trend/day | Breach date | Days left | Status | Urgency |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for e in entries:
        f = e.forecast
        lines.append(
            f"| {e.service.name} | {e.service.criticality} | {e.service.owner} "
            f"| {f.latest_value:.1f}{e.service.unit} | {e.service.threshold:.1f}{e.service.unit} "
            f"| {f.slope_per_day:+.2f}{e.service.unit} | {f.breach_day.isoformat() if f.breach_day else '-'} "
            f"| {f.days_until_breach if f.days_until_breach is not None else '-'} | {e.status} | {e.urgency_score} |"
        )
    return "\n".join(lines)
