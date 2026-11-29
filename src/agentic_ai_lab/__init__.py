def main() -> None:
    import uvicorn

    uvicorn.run("agentic_ai_lab.main:app", host="127.0.0.1", port=8000)
