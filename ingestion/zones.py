"""Load the static taxi zones CSV."""
from __future__ import annotations

import logging
from pathlib import Path

log = logging.getLogger(__name__)

DEFAULT_ZONES_PATH = Path("data/taxi_zones.csv")


def zones_path(override: Path | None = None) -> Path:
    path = override or DEFAULT_ZONES_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Zones file not found at {path}. Run: "
            f"curl -o data/taxi_zones.csv "
            f"https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
        )
    return path