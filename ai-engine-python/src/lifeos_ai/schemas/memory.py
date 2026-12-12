"""Validated contracts for conversations and user-controlled personal memories."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class ConversationCreateRequest(BaseModel):
    title: str = Field(default="New conversation", min_length=1, max_length=180)


class ConversationResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class MessageCreateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=12000)


class MessageResponse(BaseModel):
    id: int
    role: Literal["USER", "ASSISTANT", "SYSTEM"]
    content: str
    created_at: datetime


class MemoryCreateRequest(BaseModel):
    content: str = Field(min_length=3, max_length=2000)
    memory_type: Literal["LONG_TERM", "SEMANTIC", "EPISODIC", "SHORT_TERM"] = "SEMANTIC"
    category: str = Field(default="general", max_length=80)
    confidence: float = Field(default=1.0, ge=0, le=1)


class MemoryUpdateRequest(BaseModel):
    content: str | None = Field(default=None, min_length=3, max_length=2000)
    memory_type: Literal["LONG_TERM", "SEMANTIC", "EPISODIC", "SHORT_TERM"] | None = None
    category: str | None = Field(default=None, max_length=80)
    confidence: float | None = Field(default=None, ge=0, le=1)
    active: bool | None = None


class MemorySearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    limit: int = Field(default=8, ge=1, le=20)
