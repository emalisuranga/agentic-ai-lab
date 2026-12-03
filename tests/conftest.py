"""Shared fixtures.

Tests must never call the real OpenAI API or depend on the developer's
`.env`. Settings and the OpenAI client are swapped in via FastAPI's
`dependency_overrides`, so no real client is ever created.
"""

from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from japan_buddy.api.legacy import get_openai_client
from japan_buddy.core.config import Settings, get_settings
from japan_buddy.main import create_app


@pytest.fixture
def settings() -> Settings:
    """Deterministic settings that ignore `.env`. Tests may mutate them.

    No database is configured, so unit tests never open a DB connection.
    """
    return Settings(
        _env_file=None,
        environment="test",
        openai_api_key=SecretStr("test-key"),
        openai_model="test-model",
        database_url=None,
    )


@pytest.fixture
def fake_openai() -> SimpleNamespace:
    """Stand-in for AsyncOpenAI. Tests replace `responses.parse` as needed."""

    async def unexpected_call(**kwargs: Any) -> None:
        raise AssertionError("Unexpected OpenAI call")

    return SimpleNamespace(responses=SimpleNamespace(parse=unexpected_call))


@pytest.fixture
def app(settings: Settings, fake_openai: SimpleNamespace) -> FastAPI:
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_openai_client] = lambda: fake_openai
    return app


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client
