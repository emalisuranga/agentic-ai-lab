import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from agentic_ai_lab.schemas.vocabulary import DailyVocabulary

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY is missing from .env")

client = OpenAI()


def generate_daily_vocabulary() -> DailyVocabulary:
    response = client.responses.parse(
        model=os.getenv("OPENAI_MODEL", "gpt-5.4-mini"),
        input=[
            {
                "role": "system",
                "content": (
                    "You are a professional Japanese language tutor. "
                    "Teach practical Japanese vocabulary to a Sinhala speaker. "
                    "Use natural, commonly spoken Japanese. "
                    "Keep Sinhala meanings clear and accurate."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Generate exactly 10 new Japanese vocabulary words. "
                    "Include exactly 5 JLPT N5 words and 5 JLPT N4 words. "
                    "For every word provide all requested fields. "
                    "Use natural Japanese example sentences and accurate "
                    "hiragana readings and Sinhala translations."
                ),
            },
        ],
        text_format=DailyVocabulary,
    )

    vocabulary = response.output_parsed

    if vocabulary is None:
        raise RuntimeError("AI did not return parsed vocabulary data")

    # Business rule validation
    if len(vocabulary.words) != 10:
        raise ValueError("Expected exactly 10 vocabulary words")

    n5_count = sum(
        word.jlpt_level == "N5"
        for word in vocabulary.words
    )
    n4_count = sum(
        word.jlpt_level == "N4"
        for word in vocabulary.words
    )

    if n5_count != 5 or n4_count != 5:
        raise ValueError("Expected 5 N5 words and 5 N4 words")

    return vocabulary


if __name__ == "__main__":
    result = generate_daily_vocabulary()

    print(
        json.dumps(
            result.model_dump(),
            ensure_ascii=False,
            indent=2,
        )
    )
