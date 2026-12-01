# Dataset Reliability Catalog

A portfolio project for browsing synthetic analytical datasets, owners, upstream dependencies, and freshness status. It models the case where a dashboard is stale but the catalog does not identify its owner or producing job. Fictional metadata only; not connected to any employer, customer, or production catalog.

## Implemented slices

The Python/FastAPI service under `backend/` provides a read-only fixture-backed catalog with search, owner and freshness filters, stable ID-sorted pagination, detail and lineage endpoints, and UTC-aware freshness evaluation. The Java 21/Spring Boot companion API under `backend-java/` exposes the same synthetic dataset and freshness behavior at `/api/v1/datasets`. The React/TypeScript browser is under `frontend/` and proxies API requests to port 8000 by default.

Both backends use synthetic in-memory fixtures. PostgreSQL persistence, browser smoke tests, deployment, and Unity Catalog integration remain follow-up work; no live integration is claimed.

## Structure

- `backend/`: Python FastAPI app and pytest tests.
- `backend-java/`: Java 21 Spring Boot REST API and JUnit tests.
- `frontend/`: React/TypeScript catalog browser.

## Run the Python API

Requirements: Python 3.11+.

```shell
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m uvicorn catalog_api.main:app --app-dir backend --reload --port 8000
```

Run Python tests with `python -m pip install -r backend/requirements-dev.txt` and `python -m pytest backend/tests`.

## Run the Java API

Requirements: Java 21 and Maven 3.9+.

```shell
mvn -f backend-java/pom.xml test
mvn -f backend-java/pom.xml spring-boot:run
```

The Java API serves the dataset list at `http://127.0.0.1:8080/api/v1/datasets`; the Python API defaults to port 8000. Both support `search`, `ownerId`/`owner_id`, `freshness`, `limit`, and `offset` (the Java API uses camel-case `ownerId`). The frontend Vite proxy targets port 8000 and therefore uses the Python API unless its proxy target is changed.

## Run the frontend

Requirements: Node.js and npm. From `frontend/`, run `npm install` and `npm run dev`. Build production assets with `npm run build`. Dependencies are declared in `frontend/package.json`.

Never commit real metadata or credentials. No license has been selected; standard copyright restrictions apply.

Java tests can be run without network access when dependencies are already available: `mvn -o -f backend-java/pom.xml test`.
