"""ASGI entrypoint for the control-plane API.

Wires middleware and routers. Business logic lives in the application
layer; this module only assembles the app.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import approvals, auth, health, missions
from src.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="AI Enterprise OS — API",
        version="0.1.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(missions.router)
    app.include_router(approvals.router)

    @app.get("/", tags=["system"])
    def root() -> dict:
        return {"service": "aeos-api", "env": settings.app_env, "docs": "/docs"}

    return app


app = create_app()
