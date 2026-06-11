# AI Enterprise OS — Multi-Agent Workforce Platform

A workforce console for AI employees: delegate missions to a team of
specialized agents, watch the work run as a live DAG, approve the
high-stakes moments, and get an auditable, cost-attributed trail.

## Architecture
Three planes: **control** (FastAPI API + auth), **execution** (Temporal
workflows + agent workers), **data** (Postgres, Qdrant, MinIO). See
`docs/adr/` for the decisions behind this.

## Stack
- Frontend: Next.js + TypeScript + Tailwind
- Backend: FastAPI (control plane) + Temporal worker (execution plane)
- Data: PostgreSQL, Redis, Qdrant, MinIO
- Orchestration: Temporal
- Observability: OpenTelemetry, Prometheus, Grafana

## Local development
```bash
cp .env.example .env
docker compose up -d --build   # postgres, temporal (+ UI), api, web
```
- API:        http://localhost:8000  (docs at /docs, health at /health)
- Web:        http://localhost:3000
- Temporal UI: http://localhost:8080

### Backend without Docker
```bash
cd backend
python -m venv .venv && . .venv/Scripts/activate   # Windows
pip install -e ".[dev]"
uvicorn src.main:app --reload --port 8000
pytest -q
```

### Frontend without Docker
```bash
cd frontend
npm install
npm run dev
```

## Status
- **M1 (Foundations)** ✔ — stack scaffolded, API health/version, web shell.
- **M2 (Mission persistence)** ✔ — domain Mission + state machine, Postgres
  schema (Alembic 001/002), dev auth, Mission CRUD API, mission list/new/detail
  pages. Validated on SQLite (tests) + live Postgres (e2e).
- **M3 (Durable workflow, stubbed)** — in progress.
