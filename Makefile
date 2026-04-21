.PHONY: help install tf-init tf-apply ingest-zones ingest-weather ingest-trips test lint

help:
	@echo "install      - install dependencies"
	@echo "tf-init      - initialize Terraform"
	@echo "tf-apply     - apply Terraform"
	@echo "ingest-zones - load static zones lookup"
	@echo "ingest-trips YEAR=2024 MONTH=1 - load one month of trips"
	@echo "ingest-weather START=2024-01-01 END=2024-01-31 - load weather"
	@echo "test         - run pytest"
	@echo "lint         - run ruff"

install:
	pip install -e ".[dev]"

tf-init:
	cd infra/terraform && terraform init

tf-apply:
	cd infra/terraform && terraform apply

ingest-zones:
	python -m ingestion.cli zones

ingest-trips:
	python -m ingestion.cli trips --year $(YEAR) --month $(MONTH)

ingest-weather:
	ingest weather --start $(START) --end $(END)

test:
	pytest

lint:
	ruff check .