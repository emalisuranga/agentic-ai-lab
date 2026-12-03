"""Integration tests against a real PostgreSQL.

Excluded from the default run. Start the database and run them with:

    docker compose up -d
    uv run pytest -m integration

They use TEST_DATABASE_URL (environment or .env), never DATABASE_URL,
because the migration test downgrades to an empty schema.
"""

import asyncio
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import text

from japan_buddy.core.config import Settings, get_settings
from japan_buddy.db.session import create_engine, create_session_factory
from japan_buddy.main import create_app

pytestmark = pytest.mark.integration

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


class _TestDatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    test_database_url: SecretStr | None = None


@pytest.fixture
def test_database_url() -> SecretStr:
    url = _TestDatabaseSettings().test_database_url
    if url is None:
        pytest.fail("TEST_DATABASE_URL must be set to run integration tests")
    return url


@pytest.fixture
def db_settings(test_database_url: SecretStr) -> Settings:
    return Settings(_env_file=None, environment="test", database_url=test_database_url)


def test_ready_with_real_database(db_settings: Settings) -> None:
    app = create_app(db_settings)
    app.dependency_overrides[get_settings] = lambda: db_settings

    with TestClient(app) as client:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": "ok"}}


def test_session_executes_query(db_settings: Settings) -> None:
    async def run() -> int:
        engine = create_engine(db_settings)
        try:
            async with create_session_factory(engine)() as session:
                result = await session.execute(text("SELECT 1"))
                return result.scalar_one()
        finally:
            await engine.dispose()

    assert asyncio.run(run()) == 1


def test_migrations_round_trip(
    test_database_url: SecretStr, monkeypatch: pytest.MonkeyPatch
) -> None:
    # migrations/env.py reads DATABASE_URL; point it at the test database.
    monkeypatch.setenv("DATABASE_URL", test_database_url.get_secret_value())
    config = Config(str(ALEMBIC_INI))

    command.upgrade(config, "head")
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    # Fails if the ORM models and the migrated schema have drifted apart.
    command.check(config)
