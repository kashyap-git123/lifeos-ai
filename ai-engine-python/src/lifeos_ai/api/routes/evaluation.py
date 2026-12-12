"""Small deterministic planner evaluation endpoint for local regression checks."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from lifeos_ai.core.security import require_internal_service_token

router = APIRouter(
    prefix="/internal/v1/planner",
    tags=["planner-evaluation"],
    dependencies=[Depends(require_internal_service_token)],
)


class EvaluationInput(BaseModel):
    cases: list[dict] = Field(min_length=1, max_length=100)


class EvaluationResult(BaseModel):
    case_count: int
    schema_valid_rate: float
    confirmation_rate: float
    urgent_rate: float
    notes: list[str]


@router.post("/evaluate", response_model=EvaluationResult)
def evaluate(payload: EvaluationInput):
    valid = sum(
        1
        for c in payload.cases
        if isinstance(c.get("tasks", []), list) and isinstance(c.get("summary"), str)
    )
    confirmed = sum(1 for c in payload.cases if c.get("requiresConfirmation") is True)
    urgent = sum(
        1
        for c in payload.cases
        if any(isinstance(t, dict) and t.get("priority") == "URGENT" for t in c.get("tasks", []))
    )
    n = len(payload.cases)
    return EvaluationResult(
        case_count=n,
        schema_valid_rate=valid / n,
        confirmation_rate=confirmed / n,
        urgent_rate=urgent / n,
        notes=[
            "Schema and confirmation metrics are deterministic contract checks, not a measure of semantic quality.",
            "Review urgent_rate for over-prioritization and compare generated plans against a human-labelled evaluation set.",
        ],
    )
