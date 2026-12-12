"""Internal evaluation and observability APIs; exposed publicly only through authenticated Java."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.services.evaluation_metrics import aggregate_cases
from lifeos_ai.services.observability import observability_summary
from lifeos_ai.services.optional_evaluators import evaluate_with_deepeval, evaluate_with_ragas, provider_status

router = APIRouter(prefix="/internal/v1/observability", tags=["evaluation-observability"],
                   dependencies=[Depends(require_internal_service_token)])


class EvaluationRequest(BaseModel):
    cases: list[dict] = Field(min_length=1, max_length=500)
    k: int = Field(default=10, ge=1, le=100)


@router.get("/providers")
def providers():
    return provider_status()


@router.post("/evaluate/providers")
def evaluate_providers(payload: EvaluationRequest):
    return {"ragas": evaluate_with_ragas(payload.cases), "deepeval": evaluate_with_deepeval(payload.cases)}


@router.get("/summary")
def summary():
    return observability_summary()


@router.post("/evaluate")
def evaluate(payload: EvaluationRequest):
    return aggregate_cases(payload.cases, payload.k)
