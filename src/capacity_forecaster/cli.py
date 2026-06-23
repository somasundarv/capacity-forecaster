from __future__ import annotations

from pathlib import Path

import click

from .analyzer import analyze
from .catalog import load_catalog
from .report import render_markdown, render_table


@click.command()
@click.option("--catalog", "catalog_path", required=True, type=click.Path(exists=True), help="Capacity catalog YAML.")
@click.option(
    "--metrics-dir",
    "metrics_dir",
    required=True,
    type=click.Path(exists=True, file_okay=False),
    help="Directory containing each service's metric_file CSV.",
)
@click.option(
    "--lookahead-days",
    default=30,
    show_default=True,
    type=int,
    help="Flag services forecast to breach within this many days as at-risk.",
)
@click.option("--format", "fmt", type=click.Choice(["table", "markdown"]), default="table")
@click.option("--output", "output_path", type=click.Path(), default=None, help="Write markdown report to a file.")
@click.option(
    "--fail-on-risk",
    is_flag=True,
    help="Exit 1 if any service is forecast to breach within the lookahead window (or already has).",
)
def main(
    catalog_path: str,
    metrics_dir: str,
    lookahead_days: int,
    fmt: str,
    output_path: str | None,
    fail_on_risk: bool,
) -> None:
    """Forecast when each service's metric will cross its capacity threshold, from a linear trend fit."""
    services = load_catalog(catalog_path)
    entries = analyze(services, metrics_dir)

    if fmt == "table":
        render_table(entries, lookahead_days)
    else:
        markdown = render_markdown(entries)
        if output_path:
            Path(output_path).write_text(markdown + "\n")
        else:
            click.echo(markdown)

    if fail_on_risk and any(e.is_within(lookahead_days) for e in entries):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
