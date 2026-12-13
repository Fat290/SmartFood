# Backend

## Overview
The FastAPI service of Smart Food Guardian (Python 3.12, managed with uv). It serves the JSON API under `/api/v1`, server-sent events for live kitchen changes and assistant replies, and local photos under `/media`. Data is in PostgreSQL with the `vector` and `pg_trgm` extensions. Outside services are Google Gemini, Cloudinary, Open Food Facts, Google sign-in and browser push services. It is built to run as one process: rate limits, quotas, the live-event feed and the hourly reminder job all live in process memory. `Dockerfile` starts one uvicorn process on `app.main:app`.

## Subdirectories & Boundaries
- alembic: [./alembic/EGM.md](./alembic/EGM.md) - the migration environment and the 20 schema migrations
- app: [./app/EGM.md](./app/EGM.md) - the FastAPI application: `main.py`, shared setup in `core` and the five contexts in `modules`
- scripts: [./scripts/EGM.md](./scripts/EGM.md) - command-line tools: OpenAPI export, VAPID keys, USDA data loading and demo data

## Verification
- Run: `cd backend && uv run pytest --cov` (fails under 80 % line coverage, set in `pyproject.toml`)
- Lint and types: `cd backend && uv run ruff check . && uv run mypy .`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
