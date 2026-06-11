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
Phase 0 (Foundations) — M1 complete: stack scaffolded, API health +
version live, frontend shell renders system health. Next: Mission
persistence (M2).
