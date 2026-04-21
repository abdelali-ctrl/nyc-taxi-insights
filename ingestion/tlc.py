"""Download TLC yellow taxi monthly parquet files."""
from __future__ import annotations

import logging
import urllib.request
from pathlib import Path

log = logging.getLogger(__name__)

TLC_BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"


def filename_for(year: int, month: int) -> str:
    return f"yellow_tripdata_{year}-{month:02d}.parquet"


def download_yellow(year: int, month: int, download_dir: Path) -> Path:
    """Download one month of yellow taxi data. Returns local path."""
    download_dir.mkdir(parents=True, exist_ok=True)
    filename = filename_for(year, month)
    url = f"{TLC_BASE_URL}/{filename}"
    target = download_dir / filename

    if target.exists():
        log.info("Already downloaded locally: %s", filename)
        return target

    log.info("Downloading %s", url)
    urllib.request.urlretrieve(url, target)
    log.info("Saved → %s (%.1f MB)", target, target.stat().st_size / 1_048_576)
    return target