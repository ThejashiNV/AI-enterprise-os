# AI Enterprise OS — developer tasks
# Windows note: run under Git Bash or WSL, or invoke the underlying commands directly.

.PHONY: up down logs api worker web migrate seed test fmt

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f

# Local (non-docker) backend dev
api:
	cd backend && uvicorn src.main:app --reload --port 8000

worker:
	cd backend && python -m src.worker.run

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python -m src.infrastructure.persistence.seed

test:
	cd backend && pytest -q

fmt:
	cd backend && ruff format src tests && ruff check --fix src tests

web:
	cd frontend && npm run dev
