"""Strict Pydantic schemas matching the Java-to-Python API contract."""

from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


class Priority(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class UserContext(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    user_id: int = Field(alias="userId", gt=0)


TaskText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]


class TaskInterpretationRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    user_context: UserContext = Field(alias="userContext")
    text: TaskText

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value:
            raise ValueError("text must not be blank")
        return value


class TaskSuggestion(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    title: str = Field(min_length=3, max_length=240)
    description: str | None = None
    priority: Priority
    due_at: datetime | None = Field(default=None, alias="dueAt")
    confidence: float = Field(ge=0.0, le=1.0)


class TaskInterpretationResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    suggestions: list[TaskSuggestion] = Field(min_length=1, max_length=5)
    requires_confirmation: bool = Field(default=True, alias="requiresConfirmation")
