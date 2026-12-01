# Dataset Reliability Catalog

A portfolio project for browsing synthetic analytical datasets, owners, upstream dependencies, and freshness status. It models the case where a dashboard is stale but the catalog does not identify its owner or producing job. Fictional metadata only; not connected to any employer, customer, or production catalog.

## First implementation slice

The local slice provides a FastAPI read-only catalog backed by deterministic synthetic fixtures. It supports listing/filtering/pagination, dataset details, owners, upstream references, and freshness classification using an injected UTC clock and per-dataset thresholds. Missing freshness timestamps are `UNKNOWN`.

A separate React/TypeScript application is under `frontend/`. PostgreSQL persistence, browser smoke tests, deployment, and Unity Catalog integration remain follow-up work; no live integration is claimed.

## Structure

`backend/` contains the FastAPI application, catalog domain, fixture adapter, and tests. `frontend/` contains the React/TypeScript catalog browser.

## Run the API

Requirements: Python 3.11+.

```shell
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m uvicorn catalog_api.main:app --app-dir backend --reload
```

Open `http://127.0.0.1:8000/docs` for OpenAPI. Sample data is in-memory and resets on restart. Run tests after installing development requirements with `python -m pip install -r backend/requirements-dev.txt` and `python -m pytest backend/tests`.

`GET /api/v1/datasets` supports `search`, `owner_id`, `freshness`, `limit`, and `offset`. Results are sorted by ID for stable pagination. `GET /api/v1/datasets/{dataset_id}` returns the profile, owner, upstream references, and freshness. `GET /api/v1/owners` lists known owners.

A later milestone may add PostgreSQL and an authorized, read-only Unity Catalog adapter. Never commit real metadata or credentials. No license has been selected; standard copyright restrictions apply.

## Run the frontend

Requirements: Node.js and npm. From `frontend/`, run `npm install` and `npm run dev`. Vite proxies `/api` and `/health` to the local API at `127.0.0.1:8000`, so start the backend first. Build the production assets with `npm run build`. Dependencies are declared in `frontend/package.json`; they have not been installed or build-verified in this workspace.
