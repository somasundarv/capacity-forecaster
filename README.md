# capacity-forecaster

![CI](https://github.com/somasundarv/capacity-forecaster/actions/workflows/ci.yml/badge.svg)

Fits a linear trend to historical metric data (disk usage, memory, connection
pool, anything monotonic-ish) and forecasts the date each service crosses
its capacity threshold — so the provisioning ticket gets filed before the
page does, not after.

Deliberately uses plain ordinary-least-squares trend extrapolation instead
of Prophet/ARIMA. It's the same technique most capacity planning actually
runs on in practice, has zero heavy dependencies, and the math is fully
inspectable — see [Limitations](#limitations) for where a real seasonality
model would do better.

## How it works

1. **Catalog** (`catalog.py`) — each service: owner, criticality tier, which
   metric CSV to read, and the breach threshold.
2. **Metrics** (`metrics.py`) — one `date,value` CSV per service (daily
   samples).
3. **Forecast** (`forecast.py`) — ordinary least squares fit of
   `value = slope * days_since_first_sample + intercept`. Projects forward
   to the day the fitted line crosses the threshold:
   - already over threshold → 0 days, `breached`
   - flat or declining trend → no forward breach, `no growth trend`
   - otherwise → projected breach date, `at risk`
4. **Analyzer** (`analyzer.py`) — ranks services by an urgency score
   (criticality weight ÷ days remaining), so the most pressing one sorts
   first regardless of tier.

## Usage

```bash
pip install -e .

capacity-forecaster \
  --catalog examples/capacity_catalog.yaml \
  --metrics-dir examples/metrics \
  --format markdown
```

### Example

Three services, three outcomes, from 10–15 days of synthetic daily samples:

```
| Service | Criticality | Owner | Current | Threshold | Trend/day | Breach date | Days left | Status | Urgency |
|---|---|---|---|---|---|---|---|---|---|
| user-profile-connections | tier1 | identity-team | 97.0% | 95.0% | +1.00% | 2026-03-04 | 0 | breached | 300.0 |
| checkout-db-disk | tier1 | payments-team | 84.0% | 90.0% | +1.00% | 2026-03-10 | 6 | at risk | 42.9 |
| recommendation-cache-memory | tier2 | ml-platform-team | 45.5% | 90.0% | -0.50% | - | - | no growth trend | 0.0 |
```

- `user-profile-connections` already crossed 95% — top of the list regardless
  of how the other two trend.
- `checkout-db-disk` is climbing 1%/day and will hit 90% in 6 days.
- `recommendation-cache-memory` is trending *down* — no forecast, no action.

Gate CI/ops tooling on it:

```bash
capacity-forecaster --catalog ... --metrics-dir ... --lookahead-days 14 --fail-on-risk
```

## Input formats

```yaml
# capacity_catalog.yaml
services:
  - name: checkout-db-disk
    owner: payments-team
    criticality: tier1
    metric_file: checkout-db-disk.csv   # read from --metrics-dir
    threshold: 90
    unit: "%"
```

```csv
# checkout-db-disk.csv — one row per day
date,value
2026-02-18,70.0
2026-02-19,71.0
```

## Limitations

A straight-line fit assumes the trend is roughly linear and ignores
seasonality (e.g. weekly traffic cycles, end-of-month batch jobs). It will
misfire on metrics that oscillate or step-change rather than drift. Good for
"is this slowly filling up," not for noisy or cyclical signals — that's
where a real Prophet/ARIMA model earns its dependency weight.

## Development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Roadmap

- Pull metric history directly from Prometheus range queries instead of
  static CSVs.
- Add a seasonality-aware model (Prophet/ARIMA) as an alternate fit strategy
  for metrics with weekly/monthly cycles.
- Post at-risk entries to Slack/Jira as provisioning tickets automatically.

## License

MIT
