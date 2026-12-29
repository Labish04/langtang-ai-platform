# Langtang AI Platform

Open this directory in VS Code and select .venv\Scripts\python.exe as the interpreter.
The local environment uses standalone Python 3.12. For a fresh clone
with Python 3.12 installed, run py -3.12 -m venv .venv from the repository root.
No third-party packages are required for Phase 01.

## Verify in PowerShell

    .\.venv\Scripts\python.exe -m unittest discover -s tests -v
    git status --short

## Layout

- frontend/src and backend/app hold dashboard and API code.
- data-platform holds ingestion, validation, processing, geospatial code and pipelines.
- ml-platform holds domain models, integration, evaluation and inference.
- shared holds schemas, utilities and future database migrations.
- notebooks holds exploration and experiments.
- infrastructure and .github/workflows hold deployment and CI configuration.
- configs, tests and docs hold settings, checks and research notes.

Store original downloads and metadata under data/raw. Use data/interim for
intermediate files, data/processed for cleaned observations and data/features
for model inputs. Git ignores files in these four locations. Keep secrets in
.env and only share non-secret examples in .env.example.

Phase 02 will introduce PostgreSQL and PostGIS through Docker Compose.

## Project Objective

Develop an explainable, uncertainty-aware multi-hazard monitoring
and prediction framework for the Langtang Catchment, Nepal.
