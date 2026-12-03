"""Tests for `/health/ready` without a real database."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from japan_buddy.core.config import Settings, get_settings
from japan_buddy.db.session import get_engine
from japan_buddy.main import create_app


class FakeConnection:
    def __init__(self, executed: list[str]) -> None:
        self._executed = executed

    async def execute(self, statement: Any) -> None:
        self._executed.append(str(statement))


class FakeEngine:
    """Minimal stand-in for AsyncEngine.connect()."""

    def __init__(self, connect_delay: float = 0.0) -> None:
        self.executed: list[str] = []
        self._connect_delay = connect_delay

    @asynccontextmanager
    async def connect(self) -> AsyncIterator[FakeConnection]:
        await asyncio.sleep(self._connect_delay)
        yield FakeConnection(self.executed)


def test_ready_database_not_configured(client: TestClient) -> None:
    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "checks": {"database": "not_configured"},
    }


def test_ready_database_ok(app: FastAPI, client: TestClient) -> None:
    engine = FakeEngine()
    app.dependency_overrides[get_engine] = lambda: engine

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": "ok"}}
    assert engine.executed == ["SELECT 1"]


def test_ready_database_timeout(
    app: FastAPI, client: TestClient, settings: Settings
) -> None:
    settings.database_connect_timeout_seconds = 0.01
    app.dependency_overrides[get_engine] = lambda: FakeEngine(connect_delay=1.0)

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["checks"] == {"database": "unreachable"}


def test_ready_database_unreachable(settings: Settings) -> None:
    # A real engine pointed at a closed local port: the connection is refused.
    settings.database_url = SecretStr("postgresql+asyncpg://u:p@127.0.0.1:1/db")
    settings.database_connect_timeout_seconds = 2.0
    app = create_app(settings)
    app.dependency_overrides[get_settings] = lambda: settings

    with TestClient(app) as client:
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["checks"] == {"database": "unreachable"}
