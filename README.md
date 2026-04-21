# NYC Taxi Insights

End-to-end data platform on Snowflake: ingestion → dbt → ML → dashboard.

![architecture](docs/architecture.png)

## Stack
- **Ingestion**: Python + Snowflake Connector
- **Storage**: Snowflake
- **Transformation**: dbt (coming in Phase 2)
- **Orchestration**: Apache Airflow + Cosmos (coming in Phase 3)
- **ML**: Snowpark ML (coming in Phase 4)
- **Viz**: Streamlit (coming in Phase 5)
- **Infra**: Terraform
- **CI/CD**: GitHub Actions

## Quickstart

1. Copy `.env.example` → `.env`, fill in Snowflake credentials
2. `make install`
3. `make tf-init && make tf-apply`
4. Run `infra/sql/001_raw_tables.sql` in Snowflake
5. `make ingest-zones`
6. `make ingest-weather START=2024-01-01 END=2024-01-31`
7. `make ingest-trips YEAR=2024 MONTH=1`

## Project status
- [x] Phase 1 — Ingestion
- [ ] Phase 2 — dbt modeling
- [ ] Phase 3 — Airflow orchestration
- [ ] Phase 4 — ML with Snowpark
- [ ] Phase 5 — Streamlit dashboard
- [ ] Phase 6 — CI/CD + IaC polish