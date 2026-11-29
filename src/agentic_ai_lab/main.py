from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="agentic-ai-lab", version="0.1.0")


class HealthResponse(BaseModel):
    status: str


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hello from agentic-ai-lab!"}


@app.get("/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")
