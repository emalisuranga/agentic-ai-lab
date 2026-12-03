"""FastAPI application factory and ASGI entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from japan_buddy.api import health, legacy
from japan_buddy.api.v1.router import api_router
from japan_buddy.core.config import Settings, get_settings
from japan_buddy.db.session import create_engine, create_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application.

    `settings` defaults to the environment; tests pass their own.
    """
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(settings) if settings.database_url else None
        app.state.db_engine = engine
        app.state.db_session_factory = (
            create_session_factory(engine) if engine is not None else None
        )
        try:
            yield
        finally:
            if engine is not None:
                await engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        description="AI-powered Japanese language learning backend",
        version="0.2.0",
        lifespan=lifespan,
    )

    app.include_router(health.router)
    app.include_router(legacy.router)
    app.include_router(api_router, prefix="/api/v1")

    return app


app = create_app()
