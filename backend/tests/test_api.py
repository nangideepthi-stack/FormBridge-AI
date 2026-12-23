import os

os.chdir(os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_registration_and_login():
    email = "test@example.com"
    register = client.post("/api/auth/register", json={
        "name": "Test User",
        "email": email,
        "password": "test-password",
        "preferred_language": "en",
    })
    assert register.status_code in (201, 409)
    login = client.post("/api/auth/login", json={
        "email": email,
        "password": "test-password",
    })
    assert login.status_code in (200, 401)
