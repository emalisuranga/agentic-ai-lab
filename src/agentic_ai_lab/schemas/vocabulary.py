from typing import Literal

from pydantic import BaseModel, Field


class VocabularyWord(BaseModel):
    kanji: str = Field(description="Japanese word in kanji or normal written form")
    hiragana: str
    romaji: str
    sinhala_meaning: str
    english_meaning: str
    jlpt_level: Literal["N5", "N4"]
    part_of_speech: str
    example_japanese: str
    example_hiragana: str
    example_romaji: str
    example_sinhala: str


class DailyVocabulary(BaseModel):
    words: list[VocabularyWord]
