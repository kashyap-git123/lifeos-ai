from typing import Literal

from pydantic import BaseModel, Field


class UserContext(BaseModel):
    userId: int = Field(gt=0)


class ConversationCreateRequest(BaseModel):
    userContext: UserContext
    title: str = Field(default="New conversation", min_length=1, max_length=180)


class MessageCreateRequest(BaseModel):
    userContext: UserContext
    content: str = Field(min_length=1, max_length=12000)


class MemoryRecallRequest(BaseModel):
    userContext: UserContext
    query: str = Field(min_length=2, max_length=3000)
    limit: int = Field(default=8, ge=1, le=30)


class MemoryUpdateRequest(BaseModel):
    userContext: UserContext
    content: str = Field(min_length=3, max_length=2000)
    memoryType: Literal["SHORT_TERM", "LONG_TERM", "SEMANTIC", "EPISODIC"]
    category: str | None = Field(default=None, max_length=80)
    confidence: float = Field(default=0.8, ge=0, le=1)
