from __future__ import annotations
from enum import Enum
from pydantic import BaseModel


class Role(str, Enum):
    system = "system"
    user = "user"
    assistant = "assistant"


class ChatMessage(BaseModel):
    role: Role
    content: str


class GenerationRequest(BaseModel):
    messages: list[ChatMessage]
    model: str | None = None       # override the provider's default_model
    temperature: float = 0.7
    max_tokens: int | None = None


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class GenerationResponse(BaseModel):
    content: str
    provider: str
    model: str
    usage: Usage
    latency_ms: float
    finish_reason: str | None = None