"""Aggregate router for all `/api/v1` endpoints.

Feature routers (vocabulary, tutor, ...) are included here as each phase
adds them. It is intentionally empty during Phase 1.
"""

from fastapi import APIRouter

api_router = APIRouter()
