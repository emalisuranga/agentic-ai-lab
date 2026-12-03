def main() -> None:
    import uvicorn

    uvicorn.run("japan_buddy.main:app", host="127.0.0.1", port=8000)
