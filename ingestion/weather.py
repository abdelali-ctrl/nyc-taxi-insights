"""Fetch historical NYC daily weather from Open-Meteo."""
from __future__ import annotations

import csv
import logging
from datetime import date
from pathlib import Path

import requests

log = logging.getLogger(__name__)

# Central Park NYC
NYC_LAT = 40.7829
NYC_LON = -73.9654
API_URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_nyc_weather(start: date, end: date) -> list[dict]:
    """Return a list of daily weather records between start and end (inclusive)."""
    params = {
        "latitude": NYC_LAT,
        "longitude": NYC_LON,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": ",".join(
            ["temperature_2m_max", "temperature_2m_min",
             "precipitation_sum", "windspeed_10m_max"]
        ),
        "timezone": "America/New_York",
    }
    log.info("Fetching weather %s → %s", start, end)
    r = requests.get(API_URL, params=params, timeout=30)
    r.raise_for_status()
    d = r.json()["daily"]

    rows = [
        {
            "weather_date": d["time"][i],
            "temp_max_c": d["temperature_2m_max"][i],
            "temp_min_c": d["temperature_2m_min"][i],
            "precipitation_mm": d["precipitation_sum"][i],
            "wind_max_kmh": d["windspeed_10m_max"][i],
        }
        for i in range(len(d["time"]))
    ]
    log.info("Fetched %d days", len(rows))
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    log.info("Wrote %d rows → %s", len(rows), path)