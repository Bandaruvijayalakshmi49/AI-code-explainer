from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


client = TestClient(app)


def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_login_and_history():
    register = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "SecurePass123",
        },
    )
    assert register.status_code == 201
    token = register.json()["access_token"]

    login = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "SecurePass123"},
    )
    assert login.status_code == 200

    headers = {"Authorization": f"Bearer {token}"}
    history = client.get("/history", headers=headers)
    assert history.status_code == 200
    assert history.json() == []

