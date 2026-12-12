from fastapi import APIRouter, Depends

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.services.observability import snapshot
from lifeos_ai.services.phase14_evaluation import load_golden_dataset, run_golden_evaluation

router = APIRouter(
    prefix="/internal/v1/evaluation",
    tags=["evaluation-observability"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.get("/datasets")
def datasets():
    return {
        "datasets": [{"name": "rag-golden", "cases": len(load_golden_dataset()), "format": "JSONL"}]
    }


@router.post("/rag/run")
def evaluate_rag():
    return run_golden_evaluation()


@router.get("/observability")
def metrics():
    return snapshot()


@router.get("/dashboard")
def dashboard():
    return {
        "evaluation": run_golden_evaluation(),
        "observability": snapshot(),
        "integrations": {
            "ragas": "optional dependency",
            "deepeval": "optional dependency",
            "langfuse": "opt-in",
        },
    }
