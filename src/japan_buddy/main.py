"""FastAPI application factory and ASGI entry point."""

from fastapi import FastAPI

from japan_buddy.api import health, legacy
from japan_buddy.api.v1.router import api_router
from japan_buddy.core.config import get_settings


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="AI-powered Japanese language learning backend",
        version="0.2.0",
    )

    app.include_router(health.router)
    app.include_router(legacy.router)
    app.include_router(api_router, prefix="/api/v1")

    return app


app = create_app()
