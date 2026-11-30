import os

from dotenv import load_dotenv
from fastapi import FastAPI
from openai import AsyncOpenAI
from pydantic import BaseModel

load_dotenv()

app = FastAPI(
    title="Agentic AI Lab",
    description="My Agentic AI Engineering Learning Project",
    version="0.2.0",
)

client = AsyncOpenAI()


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
    return {
        "status": "ok",
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    response = await client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
        input=request.message,
        max_output_tokens=300,
    )

    return {
        "answer": response.output_text,
    }
