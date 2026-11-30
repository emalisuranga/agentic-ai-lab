import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from openai import AsyncOpenAI, OpenAIError
from pydantic import BaseModel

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
        response = await client.responses.create(
            model=MODEL,
            instructions=(
                "You are a helpful AI programming tutor. "
                "Explain technical concepts in simple Sinhala."
            ),
            input=request.message,
            max_output_tokens=500,
        )

        return {
            "user_message": request.message,
            "ai_response": response.output_text,
            "model": MODEL,
        }

    except OpenAIError as exc:
        raise HTTPException(
            status_code=502,
            detail="Could not get a response from the AI service.",
        ) from exc
