from typing import Any, Literal

from pydantic import BaseModel, Field

AgentType = Literal["TASK", "KNOWLEDGE", "RESEARCH", "SUPERVISOR"]


class UserContext(BaseModel):
    userId: int = Field(gt=0)


class AgentRunRequest(BaseModel):
    userContext: UserContext
    agentType: AgentType = "SUPERVISOR"
    input: str = Field(min_length=3, max_length=12000)
    threadId: str | None = Field(default=None, max_length=120)


class AgentApprovalRequest(BaseModel):
    userContext: UserContext
    approved: bool


class AgentToolCall(BaseModel):
    name: Literal["propose_tasks", "knowledge_search", "research_synthesis"]
    arguments: dict[str, Any] = Field(default_factory=dict)


class AgentRunResponse(BaseModel):
    runId: str
    status: Literal["RUNNING", "AWAITING_APPROVAL", "COMPLETED", "REJECTED", "FAILED"]
    agentType: AgentType
    result: dict[str, Any] = Field(default_factory=dict)
    requiresApproval: bool = False
    createdAt: str
