"""Tests for the pre-existing `/`, `/health` and `/chat` endpoints.

These pin the original API contract: responses and error messages must not
change while the codebase is restructured.
"""

from types import SimpleNamespace
from typing import Any

from fastapi.testclient import TestClient
from openai import OpenAIError

from japan_buddy.api.legacy import AIExplanation
from japan_buddy.core.config import Settings


def test_root(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Agentic AI Lab",
        "status": "running",
    }


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


EXPLANATION = {
    "term": "API",
    "definition": "Programs දෙකකට එකිනෙකා එක්ක කතා කරන්න දෙන interface එකක්.",
    "example": "requests.get('https://api.example.com/users')",
    "difficulty": "beginner",
}


def test_chat(client: TestClient, fake_openai: SimpleNamespace) -> None:
    calls: list[dict[str, Any]] = []

    async def fake_parse(**kwargs: Any) -> SimpleNamespace:
        calls.append(kwargs)
        return SimpleNamespace(output_parsed=AIExplanation(**EXPLANATION))

    fake_openai.responses.parse = fake_parse

    response = client.post("/chat", json={"message": "What is an API?"})

    assert response.status_code == 200
    assert response.json() == EXPLANATION
    assert len(calls) == 1
    call = calls[0]
    assert call["model"] == "test-model"
    assert call["input"] == "What is an API?"
    assert call["text_format"] is AIExplanation
    assert "programming tutor" in call["instructions"]
    assert "Sinhala" in call["instructions"]


def test_chat_model_not_configured(client: TestClient, settings: Settings) -> None:
    # fake_openai's default parse raises if OpenAI is called.
    settings.openai_model = None

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 500
    assert response.json() == {"detail": "OPENAI_MODEL is not configured"}


def test_chat_ai_service_error(
    client: TestClient, fake_openai: SimpleNamespace
) -> None:
    async def fake_parse(**kwargs: Any) -> None:
        raise OpenAIError("connection failed")

    fake_openai.responses.parse = fake_parse

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {"detail": "AI service request failed."}


def test_chat_invalid_structured_output(
    client: TestClient, fake_openai: SimpleNamespace
) -> None:
    async def fake_parse(**kwargs: Any) -> None:
        # The model returned JSON that does not match AIExplanation.
        AIExplanation.model_validate({"term": "API"})

    fake_openai.responses.parse = fake_parse

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {"detail": "AI service request failed."}


def test_chat_no_structured_data(
    client: TestClient, fake_openai: SimpleNamespace
) -> None:
    async def fake_parse(**kwargs: Any) -> SimpleNamespace:
        return SimpleNamespace(output_parsed=None)

    fake_openai.responses.parse = fake_parse

    response = client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
    assert response.json() == {"detail": "AI did not return structured data."}


def test_chat_missing_message(client: TestClient) -> None:
    response = client.post("/chat", json={})
    assert response.status_code == 422
