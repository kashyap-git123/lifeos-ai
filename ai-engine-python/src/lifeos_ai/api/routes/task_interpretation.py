from fastapi import APIRouter, Depends

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.task_interpretation import (
    TaskInterpretationRequest,
    TaskInterpretationResponse,
)
from lifeos_ai.services.task_interpreter import interpret_task

router = APIRouter(
    prefix="/internal/v1/tasks",
    tags=["internal-ai"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.post("/interpret", response_model=TaskInterpretationResponse)
def interpret_task_request(request: TaskInterpretationRequest) -> TaskInterpretationResponse:
    return interpret_task(request)
