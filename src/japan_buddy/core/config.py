"""Application settings loaded from environment variables and `.env`."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DATABASE_URL_SCHEME = "postgresql+asyncpg://"


class Settings(BaseSettings):
    """Typed configuration for the Japan Buddy backend.

    Values come from environment variables (case-insensitive), falling back to
    a `.env` file in the working directory. Real environment variables win.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        # Never echo raw values (passwords in URLs, API keys) in errors.
        hide_input_in_errors=True,
    )

    app_name: str = "Japan Buddy API"
    environment: Literal["local", "test", "staging", "production"] = "local"

    # OpenAI. Optional here so the app can start without them; features that
    # need them check at request time and fail with a clear error.
    openai_api_key: SecretStr | None = None
    openai_model: str | None = None

    # PostgreSQL, e.g. postgresql+asyncpg://user:pass@localhost:5432/japan_buddy
    # Secret because the URL contains the password. Optional so the app
    # still starts without a database; /health/ready reports it.
    database_url: SecretStr | None = None
    database_connect_timeout_seconds: float = 5.0

    @field_validator("database_url")
    @classmethod
    def _require_asyncpg_driver(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None and not value.get_secret_value().startswith(
            DATABASE_URL_SCHEME
        ):
            raise ValueError(f"DATABASE_URL must start with {DATABASE_URL_SCHEME}")
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings instance (use as a FastAPI dependency)."""
    return Settings()
