"""Thin Snowflake client with connection context manager and helpers."""
from __future__ import annotations

import logging
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import snowflake.connector
from snowflake.connector import SnowflakeConnection

from ingestion.config import Config

log = logging.getLogger(__name__)


@contextmanager
def snowflake_connection(cfg: Config) -> Iterator[SnowflakeConnection]:
    conn = snowflake.connector.connect(
        account=cfg.sf_account,
        user=cfg.sf_user,
        password=cfg.sf_password,
        role=cfg.sf_role,
        warehouse=cfg.sf_warehouse,
        database=cfg.sf_database,
        schema=cfg.sf_schema,
    )
    try:
        yield conn
    finally:
        conn.close()


def upload_to_stage(
    conn: SnowflakeConnection, local_path: Path, stage: str, auto_compress: bool = False
) -> None:
    """PUT a local file to a Snowflake internal stage."""
    cmd = (
        f"PUT file://{local_path.resolve()} @{stage} "
        f"OVERWRITE=TRUE AUTO_COMPRESS={'TRUE' if auto_compress else 'FALSE'}"
    )
    log.info("Uploading %s → @%s", local_path.name, stage)
    conn.cursor().execute(cmd)


def already_loaded(conn: SnowflakeConnection, dataset: str, partition_key: str) -> bool:
    """Check load audit table for a successful prior load."""
    result = conn.cursor().execute(
        """
        SELECT COUNT(*)
        FROM load_audit
        WHERE dataset = %s AND partition_key = %s AND status = 'SUCCESS'
        """,
        (dataset, partition_key),
    ).fetchone()
    return result[0] > 0


def record_load(
    conn: SnowflakeConnection, dataset: str, partition_key: str, row_count: int
) -> None:
    conn.cursor().execute(
        """
        MERGE INTO load_audit t
        USING (SELECT %s AS dataset, %s AS partition_key, %s AS row_count) s
          ON t.dataset = s.dataset AND t.partition_key = s.partition_key
        WHEN MATCHED THEN UPDATE SET
            row_count = s.row_count,
            loaded_at = CURRENT_TIMESTAMP(),
            status = 'SUCCESS'
        WHEN NOT MATCHED THEN INSERT (dataset, partition_key, row_count, status)
            VALUES (s.dataset, s.partition_key, s.row_count, 'SUCCESS')
        """,
        (dataset, partition_key, row_count),
    )