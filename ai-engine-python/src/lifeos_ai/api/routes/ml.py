from fastapi import APIRouter, Depends

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.ml import ProductivityFeatures
from lifeos_ai.services.ml import (
    cluster_profiles,
    dataset_summary,
    explain_productivity,
    model_metrics,
    predict_productivity,
)

router = APIRouter(
    prefix="/internal/v1/ml",
    tags=["traditional-ml"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.get("/dataset")
def dataset():
    return dataset_summary()


@router.get("/metrics")
def metrics():
    return model_metrics()


@router.post("/predict")
def predict(request: ProductivityFeatures):
    return predict_productivity(request)


@router.post("/explain")
def explain(request: ProductivityFeatures):
    return explain_productivity(request)


@router.get("/clusters")
def clusters():
    return cluster_profiles()
