# Architecture

## Problem

Data reviewers need a quick way to inspect SaaS billing CSV files without reading code first.

## Data Flow

CSV datasets -> contracts -> validation -> profiling -> report -> clean and quarantine outputs

## Design Choices

- FastAPI provides the web routes and local API surface.
- Jinja templates keep the interface simple and server-rendered.
- SQLite stores run history without extra infrastructure.
- CSV processing uses Python standard library code so the rules are easy to inspect.
- Runtime outputs stay outside Git, while curated examples live in docs and examples.

## Tradeoffs

- The first version is local-only.
- Uploads are written to a local folder.
- The app validates files by dataset name, so input CSV names should match the contract names.
