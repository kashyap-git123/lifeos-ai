from pydantic import BaseModel, ConfigDict, Field


class ProductivityFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tasksPlanned: int = Field(ge=2, le=12)
    focusHours: float = Field(ge=0.5, le=8.0)
    interruptions: int = Field(ge=0, le=18)
    overdueTasks: int = Field(ge=0, le=8)
    estimatedMinutes: int = Field(ge=30, le=480)
    previousCompletionRate: float = Field(ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    completionLikely: bool
    completionProbability: float
    predictedActualMinutes: float
    cluster: int
    modelVersion: str
