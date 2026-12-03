"""Pre-Japan-Buddy endpoints, kept so existing clients keep working.

`/chat` is a Sinhala *programming* tutor from the original lab project. It
will be replaced by `/api/v1/tutor/chat` in Phase 4 and removed after
approval. Everything it needs lives in this one module so that removal is
a single-file deletion.
"""

from functools import lru_cache
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from openai import AsyncOpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

from japan_buddy.core.config import Settings, get_settings

router = APIRouter(tags=["legacy"])

TUTOR_INSTRUCTIONS = (
    "You are a programming tutor. "
    "Explain technical concepts in simple Sinhala. "
    "Return the explanation using the requested structure."
)


class ChatRequest(BaseModel):
    message: str


class AIExplanation(BaseModel):
    term: str
    definition: str
    example: str
    difficulty: str


@lru_cache
def get_openai_client() -> AsyncOpenAI:
    """Create the OpenAI client once, on first use.

    Temporary: Phase 2 moves client creation into the `ai/` provider layer.
    """
    api_key = get_settings().openai_api_key
    return AsyncOpenAI(api_key=api_key.get_secret_value() if api_key else None)


@router.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "Welcome to Agentic AI Lab",
        "status": "running",
    }


@router.post("/chat")
async def chat(
    request: ChatRequest,
    settings: Annotated[Settings, Depends(get_settings)],
    client: Annotated[AsyncOpenAI, Depends(get_openai_client)],
) -> dict[str, Any]:
    if not settings.openai_model:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_MODEL is not configured",
        )

    try:
        response = await client.responses.parse(
            model=settings.openai_model,
            instructions=TUTOR_INSTRUCTIONS,
            input=request.message,
            text_format=AIExplanation,
        )
    except (OpenAIError, ValidationError) as exc:
        raise HTTPException(
            status_code=502,
            detail="AI service request failed.",
        ) from exc

    result = response.output_parsed

    if result is None:
        raise HTTPException(
            status_code=502,
            detail="AI did not return structured data.",
        )

    return result.model_dump()
