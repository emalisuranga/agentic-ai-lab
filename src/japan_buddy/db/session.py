"""Async database engine, session factory and FastAPI dependencies.

The engine and session factory are created once per application in the
lifespan (see `japan_buddy.main`) and stored on `app.state`. Creating an
engine does not open a connection, so the app starts even if PostgreSQL is
down; `/health/ready` reports database availability.
"""

import asyncio
from collections.abc import AsyncIterator

from fastapi import Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from japan_buddy.core.config import Settings


def create_engine(settings: Settings) -> AsyncEngine:
    """Create the async engine from settings. Requires DATABASE_URL."""
    if settings.database_url is None:
        raise ValueError("DATABASE_URL is not configured")

    return create_async_engine(
        settings.database_url.get_secret_value(),
        # Detect connections dropped by the server before handing them out.
        pool_pre_ping=True,
        # asyncpg connect timeout, so a down database fails fast.
        connect_args={"timeout": settings.database_connect_timeout_seconds},
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    # expire_on_commit=False: objects stay readable after commit, which async
    # code needs (lazy refresh would require an await).
    return async_sessionmaker(engine, expire_on_commit=False)


async def ping_database(engine: AsyncEngine, timeout_seconds: float) -> None:
    """Run `SELECT 1`. Raises on failure or when the timeout is exceeded."""
    async with asyncio.timeout(timeout_seconds):
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))


def get_engine(request: Request) -> AsyncEngine | None:
    """FastAPI dependency: the app's engine, or None if no database is set."""
    return getattr(request.app.state, "db_engine", None)


async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    """FastAPI dependency: one session per request.

    Services commit explicitly. Anything not committed is rolled back when
    the session closes at the end of the request.
    """
    session_factory: async_sessionmaker[AsyncSession] | None = getattr(
        request.app.state, "db_session_factory", None
    )
    if session_factory is None:
        raise RuntimeError("DATABASE_URL is not configured")

    async with session_factory() as session:
        yield session
