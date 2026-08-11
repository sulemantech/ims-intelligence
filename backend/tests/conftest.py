import pytest
from fastapi.testclient import TestClient

from app.db.session import SessionLocal
from app.main import app

DEMO_USERS = {
    "admin": ("admin@southernbuild.com.au", "AdminPass123!"),
    "manager": ("manager@southernbuild.com.au", "ManagerPass123!"),
    "viewer": ("viewer@southernbuild.com.au", "ViewerPass123!"),
}


@pytest.fixture(scope="session")
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def auth_headers(client: TestClient):
    """Callable fixture: auth_headers("admin") -> {"Authorization": "Bearer ..."}"""

    def _get(role: str) -> dict[str, str]:
        email, password = DEMO_USERS[role]
        response = client.post("/api/auth/login", json={"email": email, "password": password})
        assert response.status_code == 200, response.text
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _get


@pytest.fixture()
def db_session():
    """A raw SQLAlchemy session against the real dev DB, for tests that
    need direct DB access (e.g. retrieval ingestion) rather than going
    through the HTTP API. Rolled back after each test so it doesn't leave
    test data behind in the shared dev database.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
