from fastapi.testclient import TestClient

from agentic_ai_lab.main import app

client = TestClient(app)


def test_root() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Agentic AI Lab",
        "status": "running",
    }


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat() -> None:
    response = client.post("/chat", json={"message": "Hello"})
    assert response.status_code == 200
    assert response.json() == {
        "received_message": "Hello",
        "status": "message received",
    }


def test_chat_missing_message() -> None:
    response = client.post("/chat", json={})
    assert response.status_code == 422
