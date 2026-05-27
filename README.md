# Billing Data Workbench

## Problem

This project is a local web app for reviewing SaaS billing CSV files.

It validates datasets against contracts, profiles columns, stores run history, and generates Markdown reports. It is meant to feel like a small internal data tool, not a dashboard template.

## Data Flow

CSV files -> contracts -> validation -> profiling -> report -> clean and quarantine outputs

## Design Choices

- FastAPI handles web routes and file uploads.
- Jinja templates keep the UI compact and server-rendered.
- SQLite stores validation run history locally.
- CSV parsing and validation use small Python modules.
- Runtime outputs are ignored by Git.

## How To Run

```bash
python -m pip install -e ".[dev]"
python -m pytest
uvicorn billing_data_workbench.web:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

CLI validation:

```bash
python -m billing_data_workbench.cli validate --data examples/data --contracts contracts
```

## Tests

The tests cover CSV reading, profiling, contracts, references, report generation, SQLite run storage, CLI behavior, and FastAPI routes.

## Production Notes

- A production version should store uploaded files in object storage.
- Authentication would be needed before handling real business data.
- Run history should include the source system and owner.
- Validation failures should notify the team that owns the dataset.

## Docs

- [Architecture](docs/architecture.md)
- [Sample report](docs/sample_report.md)

## Portuguese

Este projeto e uma interface web local para revisar CSVs de billing SaaS.

Ele valida contratos, gera perfil de colunas, grava historico de execucoes e cria relatorios Markdown.
