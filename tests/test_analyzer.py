from pathlib import Path

from capacity_forecaster.analyzer import analyze
from capacity_forecaster.catalog import load_catalog

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def test_end_to_end_example_fixtures_cover_all_three_statuses():
    services = load_catalog(EXAMPLES / "capacity_catalog.yaml")
    entries = analyze(services, EXAMPLES / "metrics")
    by_name = {e.service.name: e for e in entries}

    assert by_name["checkout-db-disk"].status == "at risk"
    assert by_name["recommendation-cache-memory"].status == "no growth trend"
    assert by_name["user-profile-connections"].status == "breached"


def test_at_risk_service_breaches_within_default_lookahead():
    services = load_catalog(EXAMPLES / "capacity_catalog.yaml")
    entries = analyze(services, EXAMPLES / "metrics")
    by_name = {e.service.name: e for e in entries}

    assert by_name["checkout-db-disk"].is_within(30)
    assert not by_name["recommendation-cache-memory"].is_within(30)


def test_entries_sorted_by_urgency_breached_first():
    services = load_catalog(EXAMPLES / "capacity_catalog.yaml")
    entries = analyze(services, EXAMPLES / "metrics")

    assert entries[0].status == "breached"
    assert entries[-1].status == "no growth trend"
