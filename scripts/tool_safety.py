"""Learning demo: validate tool input and check the user before a tool runs.

The model chooses tool arguments, so treat them like any untrusted input:
validate them with a Pydantic model (allowed levels, a count range) and
require an authenticated user before doing anything. No API calls.

Usage: uv run python scripts/tool_safety.py
"""

from typing import Literal

from pydantic import BaseModel, Field


class VocabularyToolInput(BaseModel):
    level: Literal["N5", "N4"]
    count: int = Field(ge=1, le=10)


def generate_vocabulary(
    user_id: str,
    request: VocabularyToolInput,
) -> dict:
    if not user_id:
        raise PermissionError("User authentication required")

    return {
        "user_id": user_id,
        "level": request.level,
        "count": request.count,
        "status": "validated",
    }


if __name__ == "__main__":
    request = VocabularyToolInput(
        level="N4",
        count=5,
    )

    result = generate_vocabulary(
        user_id="user-123",
        request=request,
    )

    print(result)
