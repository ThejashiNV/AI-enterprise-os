import os

import pytest


@pytest.fixture(scope="session", autouse=True)
def _configure_test_db(tmp_path_factory):
    """Point the app at a temp SQLite DB, create schema, seed the dev user."""
    db_path = tmp_path_factory.mktemp("db") / "test.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path.as_posix()}"
    os.environ["DEV_AUTH_SECRET"] = "test-secret"
    os.environ["DEV_USER_EMAIL"] = "dev@aeos.local"

    from src.config import get_settings

    get_settings.cache_clear()

    from src.infrastructure.persistence import models  # noqa: F401
    from src.infrastructure.persistence.database import (
        Base,
        get_engine,
        reset_engine_caches,
    )

    reset_engine_caches()
    Base.metadata.create_all(get_engine())

    from src.infrastructure.persistence.seed import seed

    seed()
    yield


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from src.main import app

    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    resp = client.post("/auth/dev-login")
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['token']}"}
