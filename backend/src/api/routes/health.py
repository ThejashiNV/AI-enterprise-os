"""Health and version endpoints.

`/health` performs *graceful* component checks: the API reports its own
liveness as 200 regardless, and annotates per-dependency status so the
endpoint is usable before Postgres/Temporal are up (M1) and meaningful
once they are.
"""

import socket

from fastapi import APIRouter

from src.config import get_settings

router = APIRouter(tags=["system"])


def _check_database() -> str:
    settings = get_settings()
    try:
        from sqlalchemy import create_engine, text
    except ModuleNotFoundError:  # driver not installed yet
        return "driver_missing"
    try:
        engine = create_engine(settings.database_url, connect_args={"connect_timeout": 2})
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        engine.dispose()
        return "ok"
    except Exception:
        return "down"


def _check_temporal() -> str:
    settings = get_settings()
    try:
        with socket.create_connection((settings.temporal_host, settings.temporal_port), timeout=2):
            return "ok"
    except OSError:
        return "down"


@router.get("/health")
def health() -> dict:
    checks = {"database": _check_database(), "temporal": _check_temporal()}
    return {"status": "ok", "service": "api", "checks": checks}


@router.get("/version")
def version() -> dict:
    return {"name": "aeos-backend", "version": "0.1.0", "env": get_settings().app_env}
