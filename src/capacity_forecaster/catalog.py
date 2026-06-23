from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

CRITICALITY_WEIGHT = {"tier1": 3, "tier2": 2, "tier3": 1}


@dataclass
class Service:
    name: str
    owner: str
    criticality: str
    metric_file: str
    threshold: float
    unit: str = "%"


def load_catalog(path: str | Path) -> list[Service]:
    data = yaml.safe_load(Path(path).read_text())
    return [
        Service(
            name=e["name"],
            owner=e.get("owner", "unknown"),
            criticality=e.get("criticality", "tier3"),
            metric_file=e["metric_file"],
            threshold=float(e["threshold"]),
            unit=e.get("unit", "%"),
        )
        for e in data["services"]
    ]
