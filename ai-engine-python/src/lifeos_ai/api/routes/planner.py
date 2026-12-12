from fastapi import APIRouter, Depends, HTTPException

from lifeos_ai.core.config import Settings, get_settings
from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.planner import PlannerRequest, PlannerResponse
from lifeos_ai.services.model_gateway import ModelUnavailable
from lifeos_ai.services.planner import create_plan

router = APIRouter(
    prefix="/internal/v1/planner",
    tags=["intelligent-planner"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.post("/plan", response_model=PlannerResponse)
async def plan(request: PlannerRequest, settings: Settings = Depends(get_settings)):
    try:
        return await create_plan(request, settings)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ModelUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/model")
async def model_status(settings: Settings = Depends(get_settings)):
    return {
        "provider": "ollama",
        "model": settings.ollama_model,
        "baseUrl": settings.ollama_base_url,
        "contextWindow": settings.ollama_num_ctx,
    }
