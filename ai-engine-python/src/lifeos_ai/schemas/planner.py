"""Validated planner request and structured response contracts."""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from lifeos_ai.schemas.task_interpretation import Priority

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]


class PlannerTaskInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    id: str | None = None
    title: ShortText
    description: str | None = None
    priority: Priority = Priority.MEDIUM
    due_at: datetime | None = Field(default=None, alias="dueAt")
    estimated_minutes: int = Field(default=30, alias="estimatedMinutes", ge=5, le=1440)
    status: Literal["TODO", "IN_PROGRESS"] = "TODO"


class PlannerRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    user_context: dict[str, str | int | bool] = Field(default_factory=dict, alias="userContext")
    text: str | None = Field(default=None, min_length=3, max_length=4000)
    tasks: list[PlannerTaskInput] = Field(default_factory=list, max_length=100)
    planning_date: date = Field(alias="planningDate")
    available_minutes: int = Field(default=420, alias="availableMinutes", ge=30, le=960)
    timezone: str = "UTC"


class PlannedTask(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    source_task_id: str | None = Field(default=None, alias="sourceTaskId")
    title: str = Field(min_length=3, max_length=240)
    description: str | None = None
    priority: Priority
    due_at: datetime | None = Field(default=None, alias="dueAt")
    estimated_minutes: int = Field(alias="estimatedMinutes", ge=5, le=1440)
    start_at: datetime | None = Field(default=None, alias="startAt")
    end_at: datetime | None = Field(default=None, alias="endAt")
    rationale: str = Field(min_length=3, max_length=500)


class PlannerResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    model: str
    provider: str
    generated_at: datetime = Field(alias="generatedAt")
    estimated_input_tokens: int = Field(alias="estimatedInputTokens", ge=0)
    tasks: list[PlannedTask] = Field(max_length=100)
    summary: str = Field(min_length=3, max_length=1000)
    requires_confirmation: bool = Field(default=True, alias="requiresConfirmation")
    warnings: list[str] = Field(default_factory=list)
