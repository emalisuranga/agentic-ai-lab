"""Health check endpoints (unversioned, used by load balancers and Docker)."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncEngine

from japan_buddy.core.config import Settings, get_settings
from japan_buddy.db.session import get_engine, ping_database

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness check: the process is up and serving requests."""
    return {"status": "ok"}


@router.get(
    "/health/ready",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Not ready"}},
)
async def ready(
    engine: Annotated[AsyncEngine | None, Depends(get_engine)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> JSONResponse:
    """Readiness check: dependencies (PostgreSQL) are reachable."""
    if engine is None:
        return _not_ready("not_configured")

    try:
        await ping_database(engine, settings.database_connect_timeout_seconds)
    # Deliberately broad: any failure (driver, network, timeout) means
    # "not ready" and must produce a 503, never a 500.
    except Exception as exc:  # noqa: BLE001
        # Log only the type: driver messages can include connection details.
        logger.warning("Database readiness check failed: %s", type(exc).__name__)
        return _not_ready("unreachable")

    return JSONResponse({"status": "ok", "checks": {"database": "ok"}})


def _not_ready(database_status: str) -> JSONResponse:
    return JSONResponse(
        {"status": "unavailable", "checks": {"database": database_status}},
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
    )
