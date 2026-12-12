from pydantic import BaseModel, Field


class UserContext(BaseModel):
    userId: int = Field(gt=0)


class DocumentUploadRequest(BaseModel):
    userContext: UserContext
    filename: str = Field(min_length=1, max_length=255)
    contentType: str = Field(default="application/octet-stream", max_length=120)
    contentBase64: str = Field(min_length=4, max_length=28_000_000)


class KnowledgeQueryRequest(BaseModel):
    userContext: UserContext
    query: str = Field(min_length=3, max_length=4000)
    limit: int = Field(default=6, ge=1, le=20)


class KnowledgeAnswerRequest(KnowledgeQueryRequest):
    pass


class RetrievalEvaluationRequest(BaseModel):
    userContext: UserContext
    cases: list[dict] = Field(min_length=1, max_length=500)


class MultiHopRequest(KnowledgeQueryRequest):
    pass
