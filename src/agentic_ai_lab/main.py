import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from openai import AsyncOpenAI, OpenAIError
from pydantic import BaseModel, ValidationError

load_dotenv()

app = FastAPI(
    title="Agentic AI Lab",
    description="My Agentic AI Engineering Learning Project",
    version="0.2.0",
)

client = AsyncOpenAI()
MODEL = os.getenv("OPENAI_MODEL")


class ChatRequest(BaseModel):
    message: str


class AIExplanation(BaseModel):
    term: str
    definition: str
    example: str
    difficulty: str


@app.get("/")
async def root():
    return {
        "message": "Welcome to Agentic AI Lab",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat(request: ChatRequest):

    if not MODEL:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_MODEL is not configured",
        )

    try:
        response = await client.responses.parse(
            model=MODEL,
            instructions=(
                "You are a programming tutor. "
                "Explain technical concepts in simple Sinhala. "
                "Return the explanation using the requested structure."
            ),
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
