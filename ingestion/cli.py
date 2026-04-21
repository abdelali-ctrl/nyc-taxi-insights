"""CLI for running ingestion tasks locally. Also callable from Airflow later."""
from __future__ import annotations

import logging
from datetime import date

import typer
from rich.logging import RichHandler

from ingestion.config import Config
from ingestion.loader import load_weather, load_yellow_trips, load_zones

app = typer.Typer(help="NYC Taxi Insights ingestion CLI")
logging.basicConfig(
    level=logging.INFO, format="%(message)s", handlers=[RichHandler(rich_tracebacks=True)]
)


@app.command()
def trips(
    year: int = typer.Option(..., help="Year, e.g., 2024"),
    month: int = typer.Option(..., min=1, max=12),
    force: bool = typer.Option(False, help="Reload even if already loaded"),
):
    """Load one month of yellow taxi trips."""
    cfg = Config.from_env()
    load_yellow_trips(cfg, year, month, force=force)


@app.command()
def weather(
    start: str = typer.Option(..., help="YYYY-MM-DD"),
    end: str = typer.Option(..., help="YYYY-MM-DD"),
    force: bool = typer.Option(False, help="Reload even if already loaded"),
):
    """Load NYC daily weather between start and end (inclusive)."""
    cfg = Config.from_env()
    load_weather(cfg, date.fromisoformat(start), date.fromisoformat(end), force=force)


@app.command()
def zones(force: bool = typer.Option(False)):
    """Load the static taxi zones lookup."""
    cfg = Config.from_env()
    load_zones(cfg, force=force)


@app.command()
def month(
    year: int = typer.Option(...),
    month: int = typer.Option(..., min=1, max=12),
    force: bool = typer.Option(False),
):
    """Convenience: load trips + weather for a full calendar month."""
    cfg = Config.from_env()
    first = date(year, month, 1)
    last = (date(year + (month // 12), (month % 12) + 1, 1).replace(day=1)
            .replace(year=year + (month // 12), month=(month % 12) + 1, day=1)
            if month < 12 else date(year, 12, 31))
    # Simpler: use calendar
    import calendar
    last = date(year, month, calendar.monthrange(year, month)[1])

    load_zones(cfg, force=force)
    load_weather(cfg, first, last, force=force)
    load_yellow_trips(cfg, year, month, force=force)


if __name__ == "__main__":
    app()