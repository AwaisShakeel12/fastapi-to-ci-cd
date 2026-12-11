
import pytest
from fastapi.testclient import TestClient

from main import app, MESSAGES

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_messages():
    """Keep message data clean between tests."""
    MESSAGES.clear()
    yield
    MESSAGES.clear()


def test_homepage():
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "time" in response.json()


def test_profile():
    response = client.get("/api/profile")

    assert response.status_code == 200
    assert response.json()["name"] == "Awais"
    assert response.json()["role"] == "Backend Developer"


def test_projects():
    response = client.get("/api/projects")

    assert response.status_code == 200
    data = response.json()

    assert data["count"] == len(data["items"])
    assert data["count"] > 0


def test_skills():
    response = client.get("/api/skills")

    assert response.status_code == 200

    for skill in response.json()["items"]:
        assert 0 <= skill["level"] <= 100


def test_contact_message():
    payload = {
        "name": "Test User",
        "email": "test@example.com",
        "message": "This is a test message."
    }

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 201
    assert response.json()["ok"] is True
    assert response.json()["record"]["name"] == "Test User"


def test_invalid_contact_email():
    payload = {
        "name": "Test User",
        "email": "invalid-email",
        "message": "Testing invalid email."
    }

    response = client.post("/api/contact", json=payload)

    assert response.status_code == 422


def test_list_messages():
    payload = {
        "name": "Test User",
        "email": "test@example.com",
        "message": "Hello!"
    }

    client.post("/api/contact", json=payload)

    response = client.get("/api/messages")

    assert response.status_code == 200
    assert response.json()["count"] == 1
