"""Application settings loaded from environment variables and `.env`."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed configuration for the Japan Buddy backend.

    Values come from environment variables (case-insensitive), falling back to
    a `.env` file in the working directory. Real environment variables win.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Japan Buddy API"
    environment: Literal["local", "test", "staging", "production"] = "local"

    # OpenAI. Optional here so the app can start without them; features that
    # need them check at request time and fail with a clear error.
    openai_api_key: SecretStr | None = None
    openai_model: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings instance (use as a FastAPI dependency)."""
    return Settings()
