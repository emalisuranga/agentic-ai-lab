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


EXPLANATION = {
    "term": "API",
    "definition": "Programs දෙකකට එකිනෙකා එක්ක කතා කරන්න දෙන interface එකක්.",
    "example": "requests.get('https://api.example.com/users')",
    "difficulty": "beginner",
}


def test_chat(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict] = []

    async def fake_parse(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(output_parsed=main_module.AIExplanation(**EXPLANATION))

    monkeypatch.setattr(main_module.client.responses, "parse", fake_parse)
    monkeypatch.setattr(main_module, "MODEL", "test-model")

    response = client.post("/chat", json={"message": "What is an API?"})

    assert response.status_code == 200
    assert response.json() == EXPLANATION
    assert len(calls) == 1
    call = calls[0]
    assert call["model"] == "test-model"
    assert call["input"] == "What is an API?"
    assert call["text_format"] is main_module.AIExplanation
    assert "programming tutor" in call["instructions"]
    assert "Sinhala" in call["instructions"]


def test_chat_model_not_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_parse(**kwargs):
        raise AssertionError("OpenAI must not be called without a model")

    monkeypatch.setattr(main_module.client.responses, "parse", fake_parse)
    monkeypatch.setattr(main_module, "MODEL", None)

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 500
    assert response.json() == {"detail": "OPENAI_MODEL is not configured"}


def test_chat_ai_service_error(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_parse(**kwargs):
        raise OpenAIError("connection failed")

    monkeypatch.setattr(main_module.client.responses, "parse", fake_parse)
    monkeypatch.setattr(main_module, "MODEL", "test-model")

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {"detail": "AI service request failed."}


def test_chat_invalid_structured_output(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_parse(**kwargs):
        # The model returned JSON that does not match AIExplanation.
        main_module.AIExplanation.model_validate({"term": "API"})

    monkeypatch.setattr(main_module.client.responses, "parse", fake_parse)
    monkeypatch.setattr(main_module, "MODEL", "test-model")

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {"detail": "AI service request failed."}


def test_chat_no_structured_data(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_parse(**kwargs):
        return SimpleNamespace(output_parsed=None)

    monkeypatch.setattr(main_module.client.responses, "parse", fake_parse)
    monkeypatch.setattr(main_module, "MODEL", "test-model")

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {"detail": "AI did not return structured data."}


def test_chat_missing_message() -> None:
    response = client.post("/chat", json={})
    assert response.status_code == 422
