from fastapi import APIRouter, Depends, Query

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.agents import AgentApprovalRequest, AgentRunRequest
from lifeos_ai.services.agents import approve_agent_run, get_agent_run, list_agent_runs, run_agent

router = APIRouter(
    prefix="/internal/v1/agents",
    tags=["agents"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.post("/runs")
def create_run(request: AgentRunRequest):
    return run_agent(request.userContext.userId, request.agentType, request.input)


@router.get("/runs")
def runs(user_id: int, limit: int = Query(default=30, ge=1, le=100)):
    return {"runs": list_agent_runs(user_id, limit)}


@router.get("/runs/{run_id}")
def run_detail(run_id: str, user_id: int):
    return get_agent_run(user_id, run_id)


@router.post("/runs/{run_id}/approval")
def approval(run_id: str, request: AgentApprovalRequest):
    return approve_agent_run(request.userContext.userId, run_id, request.approved)


@router.get("/tools")
def tools():
    return {
        "tools": [
            {
                "name": "propose_tasks",
                "description": "Create task proposals; requires human approval and Java persistence.",
            },
            {
                "name": "knowledge_search",
                "description": "Search the authenticated user's private knowledge documents.",
            },
            {
                "name": "research_synthesis",
                "description": "Generate source-cited research from the user's private documents.",
            },
        ]
    }
