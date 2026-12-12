from fastapi import APIRouter, Depends, HTTPException, status

from lifeos_ai.core.config import Settings, get_settings
from lifeos_ai.schemas.health import HealthResponse, ReadinessResponse

router = APIRouter(tags=["health"])


@router.get("/health/live", response_model=HealthResponse)
def liveness(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(status="UP", service=settings.service_name)


@router.get("/health/ready", response_model=ReadinessResponse)
def readiness(settings: Settings = Depends(get_settings)) -> ReadinessResponse:
    if not settings.internal_api_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Internal service authentication is not configured",
        )
    return ReadinessResponse(
        status="UP", checks={"internalAuthentication": "UP", "interpreter": "UP"}
    )
