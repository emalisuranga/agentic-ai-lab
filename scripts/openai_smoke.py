"""Manual smoke test: check the configured OpenAI key and model work.

Makes one paid API call. Not part of the pytest suite.

Usage: uv run python scripts/openai_smoke.py
"""

from openai import OpenAI

from japan_buddy.core.config import get_settings

settings = get_settings()

if settings.openai_api_key is None:
    raise RuntimeError("OPENAI_API_KEY is not configured")
if not settings.openai_model:
    raise RuntimeError("OPENAI_MODEL is not configured")

client = OpenAI(api_key=settings.openai_api_key.get_secret_value())

response = client.responses.create(
    model=settings.openai_model,
    input="Explain Agentic AI in simple Sinhala.",
)

print(response.output_text)
