def test_login_succeeds_for_seeded_demo_users(client, auth_headers):
    for role in ("admin", "manager", "viewer"):
        headers = auth_headers(role)
        response = client.get("/api/company", headers=headers)
        assert response.status_code == 200


def test_login_fails_for_wrong_password(client):
    response = client.post(
        "/api/auth/login", json={"email": "admin@southernbuild.com.au", "password": "wrong"}
    )
    assert response.status_code == 401


def test_unauthenticated_request_is_rejected(client):
    response = client.get("/api/projects")
    assert response.status_code in (401, 403)


def test_viewer_cannot_create_incident(client, auth_headers):
    response = client.post(
        "/api/incidents",
        headers=auth_headers("viewer"),
        json={"incident_date": "2026-08-01", "category": "safety", "severity": "minor"},
    )
    assert response.status_code == 403


def test_manager_can_create_incident(client, auth_headers):
    response = client.post(
        "/api/incidents",
        headers=auth_headers("manager"),
        json={"incident_date": "2026-08-01", "category": "safety", "severity": "minor"},
    )
    assert response.status_code == 201
    assert response.json()["category"] == "safety"
