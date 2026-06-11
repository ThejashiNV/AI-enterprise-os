def test_requires_auth(client):
    assert client.get("/missions").status_code == 401
    assert client.post("/missions", json={"title": "t", "prompt": "p"}).status_code == 401


def test_me(client, auth_headers):
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert "org_id" in resp.json()


def test_create_list_get_mission(client, auth_headers):
    create = client.post(
        "/missions",
        headers=auth_headers,
        json={"title": "Research Indian EV startups", "prompt": "Build a report"},
    )
    assert create.status_code == 201, create.text
    created = create.json()
    assert created["status"] == "DRAFT"
    assert created["title"] == "Research Indian EV startups"
    mission_id = created["id"]

    listed = client.get("/missions", headers=auth_headers)
    assert listed.status_code == 200
    assert any(m["id"] == mission_id for m in listed.json())

    got = client.get(f"/missions/{mission_id}", headers=auth_headers)
    assert got.status_code == 200
    assert got.json()["id"] == mission_id


def test_create_validation_rejects_empty(client, auth_headers):
    resp = client.post("/missions", headers=auth_headers, json={"title": "", "prompt": ""})
    assert resp.status_code == 422


def test_get_missing_mission_404(client, auth_headers):
    resp = client.get("/missions/00000000-0000-0000-0000-000000000000", headers=auth_headers)
    assert resp.status_code == 404
