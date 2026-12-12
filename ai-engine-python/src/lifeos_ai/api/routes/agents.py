"""Authenticated-by-Java internal API for persistent multi-agent workflows."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from lifeos_ai.core.config import Settings, get_settings
from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.agents import (
    AgentApprovalRequest, AgentRunCreateRequest, AgentRunResponse, MCPToolSummary,
)
from lifeos_ai.services.agent_graph import AgentRunner
from lifeos_ai.services.agent_store import AgentStore
from lifeos_ai.services.mcp_registry import MCPRegistry

router = APIRouter(prefix="/internal/v1/agents", tags=["ai-agents"],
                   dependencies=[Depends(require_internal_service_token)])


@router.post("/runs", response_model=AgentRunResponse, status_code=status.HTTP_201_CREATED)
async def create_run(user_id: int = Query(gt=0), request: AgentRunCreateRequest = ...,
                     settings: Settings = Depends(get_settings)):
    try:
        result = await AgentRunner(settings).start(user_id, request.goal.strip(), request.agents)
        return result
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Agent execution failed; check Ollama, PostgreSQL and configured tools.") from exc


@router.get("/runs", response_model=list[AgentRunResponse])
def list_runs(user_id: int = Query(gt=0), limit: int = Query(default=30, ge=1, le=100)):
    try:
        return AgentStore().list_runs(user_id, limit)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Agent execution history is unavailable.") from exc


@router.get("/runs/{run_id}", response_model=AgentRunResponse)
def get_run(run_id: UUID, user_id: int = Query(gt=0)):
    try:
        result = AgentStore().get_run(user_id, run_id)
        if not result:
            raise HTTPException(status_code=404, detail="Agent run not found.")
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Agent execution history is unavailable.") from exc


@router.post("/runs/{run_id}/approval", response_model=AgentRunResponse)
async def approve_run(run_id: UUID, request: AgentApprovalRequest, user_id: int = Query(gt=0),
                      settings: Settings = Depends(get_settings)):
    try:
        result = await AgentRunner(settings).resume(user_id, run_id, request.approved, request.reason)
        if not result:
            raise HTTPException(status_code=404, detail="Agent run not found.")
        return result
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Agent approval could not be processed.") from exc


@router.get("/mcp/tools", response_model=list[MCPToolSummary])
async def list_mcp_tools(settings: Settings = Depends(get_settings)):
    try:
        return await MCPRegistry(settings).discover()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="MCP tool discovery is unavailable.") from exc
