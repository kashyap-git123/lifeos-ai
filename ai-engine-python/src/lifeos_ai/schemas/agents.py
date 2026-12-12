"""Request and response contracts for owner-scoped LangGraph agent workflows."""
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

AgentName = Literal["task", "knowledge", "research"]


class AgentRunCreateRequest(BaseModel):
    goal: str = Field(min_length=5, max_length=6000)
    agents: list[AgentName] | None = Field(default=None, max_length=3)

    @field_validator("agents")
    @classmethod
    def unique_agents(cls, value):
        if value is not None and len(value) != len(set(value)):
            raise ValueError("Agent names must be unique.")
        return value


class AgentApprovalRequest(BaseModel):
    approved: bool
    reason: str | None = Field(default=None, max_length=1000)


class AgentEventResponse(BaseModel):
    id: int
    event_type: str
    node_name: str
    message: str
    payload: dict[str, Any]
    created_at: datetime


class AgentRunResponse(BaseModel):
    id: UUID
    goal: str
    requested_agents: list[str]
    status: Literal["PENDING", "RUNNING", "WAITING_APPROVAL", "COMPLETED", "REJECTED", "FAILED"]
    result: dict[str, Any] | None = None
    pending_approval: dict[str, Any] | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime
    events: list[AgentEventResponse] = Field(default_factory=list)


class MCPToolSummary(BaseModel):
    server: str
    tool: str
    description: str
    input_schema: dict[str, Any] = Field(default_factory=dict)
