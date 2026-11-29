from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Agentic AI Lab",
    description="My Agentic AI Engineering Learning Project",
    version="0.1.0",
)


# Request data model
class ChatRequest(BaseModel):
    message: str


# Home endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to Agentic AI Lab",
        "status": "running",
    }


# Health check endpoint
@app.get("/health")
async def health():
    return {
        "status": "ok",
    }


# Chat endpoint
@app.post("/chat")
async def chat(request: ChatRequest):
    return {
        "received_message": request.message,
        "status": "message received",
    }
