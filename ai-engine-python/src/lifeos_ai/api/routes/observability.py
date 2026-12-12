"""Internal evaluation and observability APIs; exposed publicly only through authenticated Java."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.services.evaluation_metrics import aggregate_cases
from lifeos_ai.services.observability import observability_summary

router = APIRouter(prefix="/internal/v1/observability", tags=["evaluation-observability"],
                   dependencies=[Depends(require_internal_service_token)])


class EvaluationRequest(BaseModel):
    cases: list[dict] = Field(min_length=1, max_length=500)
    k: int = Field(default=10, ge=1, le=100)


@router.get("/summary")
def summary():
    return observability_summary()


@router.post("/evaluate")
def evaluate(payload: EvaluationRequest):
    return aggregate_cases(payload.cases, payload.k)
