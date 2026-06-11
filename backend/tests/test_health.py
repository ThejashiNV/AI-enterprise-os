from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_health_returns_ok_and_component_checks():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "api"
    assert "database" in body["checks"]
    assert "temporal" in body["checks"]


def test_version():
    resp = client.get("/version")
    assert resp.status_code == 200
    assert resp.json()["name"] == "aeos-backend"


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["service"] == "aeos-api"
