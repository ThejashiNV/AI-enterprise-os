# Demo runbook — first end-to-end mission

## Prereqs
```bash
docker compose up -d postgres temporal temporal-ui
cd backend && alembic upgrade head && python -m src.infrastructure.persistence.seed
# terminal 1: worker (execution plane)
python -m src.worker.run
# terminal 2: api (control plane)
uvicorn src.main:app --port 8000
# terminal 3: web
cd frontend && npm run dev
```

## Happy path
1. Open http://localhost:3000 → Missions → Start Mission.
2. Prompt: "Research Indian EV startups and create a report." → Create.
3. On the mission page, click **Run**. Watch the DAG: planner → researcher
   → writer → critic light up; events stream in.
4. Workflow pauses at **AWAITING_APPROVAL**. Click **Approve**.
5. Mission completes; the report renders.

## Crash-resume (headline)
1. Run a mission; let it reach **AWAITING_APPROVAL**.
2. Kill the worker process (Ctrl+C in terminal 1).
3. Confirm the mission is still `AWAITING_APPROVAL` (state survives in Temporal).
4. Restart the worker (`python -m src.worker.run`).
5. Approve → the workflow **resumes from the gate** and completes. No work lost.

Verified programmatically on 2026-06-11: all 4 agent steps completed,
gate paused, worker killed (0 processes), worker restarted, approval signal
resumed the run to COMPLETED with the report intact.
