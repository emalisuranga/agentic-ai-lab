from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import agentic_ai_lab.main as main_module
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


def test_chat(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict] = []

    async def fake_create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(output_text="Hi there!")

    monkeypatch.setattr(main_module.client.responses, "create", fake_create)
    monkeypatch.setenv("OPENAI_MODEL", "test-model")

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 200
    assert response.json() == {"answer": "Hi there!"}
    assert calls == [
        {"model": "test-model", "input": "Hello", "max_output_tokens": 300}
    ]


def test_chat_missing_message() -> None:
    response = client.post("/chat", json={})
    assert response.status_code == 422
