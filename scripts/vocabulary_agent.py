"""Learning demo: OpenAI function calling (tools) with a manual tool loop.

The model can call two local Python functions ("tools"): one returns the words
the user already knows, the other prepares a vocabulary request. This script
runs the loop: send the request, execute any tool calls the model asks for,
send the results back, and repeat until the model gives a final answer.

This is a standalone experiment, not part of the app (agents are Phase 6 in
docs/backend-architecture.md). It makes paid API calls.

Usage: uv run python scripts/vocabulary_agent.py
"""

import json
from typing import Any

from openai import OpenAI

from japan_buddy.core.config import get_settings

settings = get_settings()

if settings.openai_api_key is None:
    raise RuntimeError("OPENAI_API_KEY is not configured")
if not settings.openai_model:
    raise RuntimeError("OPENAI_MODEL is not configured")

client = OpenAI(api_key=settings.openai_api_key.get_secret_value())
MODEL = settings.openai_model

INSTRUCTIONS = (
    "You are a Japanese vocabulary assistant. "
    "Check existing vocabulary before preparing new words. "
    "Use the tools when appropriate."
)

MAX_TOOL_ROUNDS = 5

# Sample data for our first demo
EXISTING_WORDS = ["買う", "店", "値段"]


# Tool 1
def get_existing_vocabulary() -> list[str]:
    return EXISTING_WORDS


# Tool 2
def generate_vocabulary(
    level: str,
    category: str,
    count: int,
    exclude_words: list[str],
) -> dict[str, Any]:
    return {
        "level": level,
        "category": category,
        "count": count,
        "exclude_words": exclude_words,
        "message": "Generate new vocabulary excluding existing words.",
    }


# Tool definitions
tools: list[dict[str, Any]] = [
    {
        "type": "function",
        "name": "get_existing_vocabulary",
        "description": "Get words the user has already learned.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "generate_vocabulary",
        "description": "Prepare a new vocabulary generation request.",
        "parameters": {
            "type": "object",
            "properties": {
                "level": {"type": "string"},
                "category": {"type": "string"},
                "count": {"type": "integer"},
                "exclude_words": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "level",
                "category",
                "count",
                "exclude_words",
            ],
            "additionalProperties": False,
        },
        "strict": True,
    },
]


# Tool execution loop
def run_agent(user_request: str) -> str:
    response = client.responses.create(
        model=MODEL,
        instructions=INSTRUCTIONS,
        input=user_request,
        tools=tools,
    )

    for _ in range(MAX_TOOL_ROUNDS):
        function_calls = [
            item for item in response.output if item.type == "function_call"
        ]

        if not function_calls:
            return response.output_text

        tool_outputs = []

        for call in function_calls:
            args = json.loads(call.arguments)

            if call.name == "get_existing_vocabulary":
                result: Any = get_existing_vocabulary()

            elif call.name == "generate_vocabulary":
                result = generate_vocabulary(**args)

            else:
                raise ValueError(f"Unknown tool: {call.name}")

            tool_outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(result, ensure_ascii=False),
                }
            )

        # Instructions are not carried over by previous_response_id,
        # so send them again with every follow-up request.
        response = client.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools,
        )

    raise RuntimeError("Maximum tool iterations exceeded")


if __name__ == "__main__":
    result = run_agent(
        "Give me 5 new N4 shopping vocabulary words. "
        "Do not repeat words I have already learned."
    )
    print(result)
