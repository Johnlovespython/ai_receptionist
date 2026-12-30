from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

Language = Literal["ka", "en", "ru"]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    thread_id: UUID
    language: Language = "ka"


class Utterance(BaseModel):
    type: Literal["utterance"]
    thread_id: UUID
    language: Language
    sample_rate: Literal[16000, 22050, 24000, 32000, 44100, 48000]
    turn: int = Field(ge=0, lt=2**32)
