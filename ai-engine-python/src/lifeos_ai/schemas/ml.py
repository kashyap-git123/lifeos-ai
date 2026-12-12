from pydantic import BaseModel, Field


class ProductivityFeatures(BaseModel):
    tasksPlanned: int = Field(ge=0, le=30)
    focusHours: float = Field(ge=0, le=16)
    interruptions: int = Field(ge=0, le=50)
    overdueTasks: int = Field(ge=0, le=30)
    estimatedMinutes: int = Field(ge=5, le=1440)
    previousCompletionRate: float = Field(ge=0, le=1)


class PredictionResponse(BaseModel):
    completionLikely: bool
    completionProbability: float
    predictedActualMinutes: float
    cluster: int
    modelVersion: str
