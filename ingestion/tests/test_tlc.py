"""Basic tests for the ingestion module."""
from datetime import date

from ingestion.tlc import filename_for


def test_filename_zero_pads_month():
    assert filename_for(2024, 1) == "yellow_tripdata_2024-01.parquet"
    assert filename_for(2024, 12) == "yellow_tripdata_2024-12.parquet"


def test_filename_for_handles_all_months():
    for m in range(1, 13):
        assert filename_for(2023, m).endswith(f"2023-{m:02d}.parquet")