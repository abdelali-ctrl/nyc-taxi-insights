"""High-level load orchestration: stage → copy → audit."""
from __future__ import annotations

import logging
from datetime import date
from pathlib import Path

from snowflake.connector import SnowflakeConnection

from ingestion import tlc, weather, zones
from ingestion.config import Config
from ingestion.snowflake_client import (
    already_loaded, record_load, snowflake_connection, upload_to_stage,
)

log = logging.getLogger(__name__)


def load_yellow_trips(cfg: Config, year: int, month: int, force: bool = False) -> int:
    partition_key = f"{year}-{month:02d}"

    with snowflake_connection(cfg) as conn:
        if not force and already_loaded(conn, "yellow_trips", partition_key):
            log.info("Skipping yellow_trips %s (already loaded). Use --force to reload.",
                     partition_key)
            return 0

        local_file = tlc.download_yellow(year, month, cfg.download_dir)
        upload_to_stage(conn, local_file, stage="STG_TLC")

        cursor = conn.cursor()
        # Truncate the partition first if re-loading
        cursor.execute(
            "DELETE FROM yellow_trips WHERE source_file = %s",
            (local_file.name,),
        )
        # COPY INTO with schema match so new columns like cbd_congestion_fee don't break
        cursor.execute(f"""
            COPY INTO yellow_trips
            FROM (
                SELECT
                    $1:VendorID::INTEGER,
                    $1:tpep_pickup_datetime::TIMESTAMP_NTZ,
                    $1:tpep_dropoff_datetime::TIMESTAMP_NTZ,
                    $1:passenger_count::NUMBER(10, 2),
                    $1:trip_distance::NUMBER(10, 2),
                    $1:RatecodeID::NUMBER(10, 2),
                    $1:store_and_fwd_flag::VARCHAR,
                    $1:PULocationID::INTEGER,
                    $1:DOLocationID::INTEGER,
                    $1:payment_type::INTEGER,
                    $1:fare_amount::NUMBER(10, 2),
                    $1:extra::NUMBER(10, 2),
                    $1:mta_tax::NUMBER(10, 2),
                    $1:tip_amount::NUMBER(10, 2),
                    $1:tolls_amount::NUMBER(10, 2),
                    $1:improvement_surcharge::NUMBER(10, 2),
                    $1:total_amount::NUMBER(10, 2),
                    $1:congestion_surcharge::NUMBER(10, 2),
                    $1:Airport_fee::NUMBER(10, 2),
                    $1:cbd_congestion_fee::NUMBER(10, 2),
                    METADATA$FILENAME,
                    CURRENT_TIMESTAMP()
                FROM @STG_TLC/{local_file.name}
            )
            FILE_FORMAT = (FORMAT_NAME = FF_PARQUET)
            ON_ERROR = 'ABORT_STATEMENT'
        """)

        row_count = cursor.execute(
            "SELECT COUNT(*) FROM yellow_trips WHERE source_file = %s",
            (local_file.name,),
        ).fetchone()[0]

        record_load(conn, "yellow_trips", partition_key, row_count)
        conn.commit()
        log.info("Loaded %d rows for %s", row_count, partition_key)
        return row_count


def load_weather(cfg: Config, start: date, end: date, force: bool = False) -> int:
    partition_key = f"{start.isoformat()}_{end.isoformat()}"

    with snowflake_connection(cfg) as conn:
        if not force and already_loaded(conn, "weather", partition_key):
            log.info("Skipping weather %s (already loaded).", partition_key)
            return 0

        rows = weather.fetch_nyc_weather(start, end)
        local_file = cfg.download_dir / f"weather_{partition_key}.csv"
        weather.write_csv(rows, local_file)

        upload_to_stage(conn, local_file, stage="STG_ETL")

        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM weather_daily WHERE weather_date BETWEEN %s AND %s",
            (start, end),
        )
        cursor.execute(f"""
            COPY INTO weather_daily (weather_date, temp_max_c, temp_min_c,
                                     precipitation_mm, wind_max_kmh)
            FROM @STG_ETL/{local_file.name}
            FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY = '"')
            ON_ERROR = 'ABORT_STATEMENT'
        """)

        row_count = cursor.execute(
            "SELECT COUNT(*) FROM weather_daily WHERE weather_date BETWEEN %s AND %s",
            (start, end),
        ).fetchone()[0]

        record_load(conn, "weather", partition_key, row_count)
        conn.commit()
        log.info("Loaded %d weather rows", row_count)
        return row_count


def load_zones(cfg: Config, force: bool = False) -> int:
    with snowflake_connection(cfg) as conn:
        if not force and already_loaded(conn, "zones", "static"):
            log.info("Skipping zones (already loaded).")
            return 0

        local_file = zones.zones_path()
        upload_to_stage(conn, local_file, stage="STG_ETL")

        cursor = conn.cursor()
        cursor.execute("TRUNCATE TABLE taxi_zones")
        cursor.execute(f"""
            COPY INTO taxi_zones (location_id, borough, zone, service_zone)
            FROM @STG_ETL/{local_file.name}
            FILE_FORMAT = (TYPE = CSV SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY = '"')
            ON_ERROR = 'ABORT_STATEMENT'
        """)

        row_count = cursor.execute("SELECT COUNT(*) FROM taxi_zones").fetchone()[0]
        record_load(conn, "zones", "static", row_count)
        conn.commit()
        log.info("Loaded %d zones", row_count)
        return row_count