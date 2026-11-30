from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from openai import OpenAIError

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
    monkeypatch.setattr(main_module, "MODEL", "test-model")

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 200
    assert response.json() == {
        "user_message": "Hello",
        "ai_response": "Hi there!",
        "model": "test-model",
    }
    assert len(calls) == 1
    call = calls[0]
    assert call["model"] == "test-model"
    assert call["input"] == "Hello"
    assert call["max_output_tokens"] == 500
    assert "programming tutor" in call["instructions"]
    assert "Sinhala" in call["instructions"]


def test_chat_model_not_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_create(**kwargs):
        raise AssertionError("OpenAI must not be called without a model")

    monkeypatch.setattr(main_module.client.responses, "create", fake_create)
    monkeypatch.setattr(main_module, "MODEL", None)

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 500
    assert response.json() == {"detail": "OPENAI_MODEL is not configured"}


def test_chat_ai_service_error(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_create(**kwargs):
        raise OpenAIError("connection failed")

    monkeypatch.setattr(main_module.client.responses, "create", fake_create)
    monkeypatch.setattr(main_module, "MODEL", "test-model")

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {
        "detail": "Could not get a response from the AI service."
    }


def test_chat_missing_message() -> None:
    response = client.post("/chat", json={})
    assert response.status_code == 422
