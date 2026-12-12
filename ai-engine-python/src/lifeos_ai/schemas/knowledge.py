"""Validated document ingestion, retrieval and evaluation contracts."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    id: int
    filename: str
    title: str
    content_type: str
    status: Literal["READY", "PROCESSING", "FAILED"]
    chunk_count: int
    created_at: datetime


class Citation(BaseModel):
    source_index: int
    document_id: int
    filename: str
    title: str
    chunk_id: int
    chunk_index: int
    page: int | None = None
    quote: str
    relevance: float


class KnowledgeQueryRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=6, ge=1, le=12)
    multi_hop: bool = False


class KnowledgeAnswer(BaseModel):
    answer: str
    citations: list[Citation]
    retrieval: dict[str, float | int | str]
    requires_review: bool = True
    warnings: list[str] = Field(default_factory=list)


class KnowledgeEvaluationCase(BaseModel):
    query: str = Field(min_length=3, max_length=1000)
    expected_document_ids: list[int] = Field(default_factory=list)
    retrieved_document_ids: list[int] = Field(default_factory=list)
    answer_has_citations: bool = False
    answer_supported: bool = False


class KnowledgeEvaluationRequest(BaseModel):
    cases: list[KnowledgeEvaluationCase] = Field(min_length=1, max_length=200)


class KnowledgeEvaluationResponse(BaseModel):
    case_count: int
    recall_at_k: float
    citation_rate: float
    support_rate: float
    notes: list[str]
