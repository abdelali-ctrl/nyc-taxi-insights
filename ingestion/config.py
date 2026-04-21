"""Central configuration loaded from environment."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    sf_account: str
    sf_user: str
    sf_password: str
    sf_role: str
    sf_warehouse: str
    sf_database: str
    sf_schema: str
    download_dir: Path

    @classmethod
    def from_env(cls) -> "Config":
        required = [
            "SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD",
            "SNOWFLAKE_ROLE", "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE",
        ]
        missing = [k for k in required if not os.getenv(k)]
        if missing:
            raise RuntimeError(f"Missing env vars: {', '.join(missing)}")

        return cls(
            sf_account=os.environ["SNOWFLAKE_ACCOUNT"],
            sf_user=os.environ["SNOWFLAKE_USER"],
            sf_password=os.environ["SNOWFLAKE_PASSWORD"],
            sf_role=os.environ["SNOWFLAKE_ROLE"],
            sf_warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
            sf_database=os.environ["SNOWFLAKE_DATABASE"],
            sf_schema=os.getenv("SNOWFLAKE_SCHEMA", "RAW"),
            download_dir=Path(os.getenv("DOWNLOAD_DIR", "./data/downloads")),
        )