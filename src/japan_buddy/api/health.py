"""Health check endpoints (unversioned, used by load balancers and Docker)."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Liveness check: the process is up and serving requests."""
    return {"status": "ok"}
