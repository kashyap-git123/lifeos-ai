"""Internal endpoints for the authenticated Java knowledge gateway."""
import hashlib
from pathlib import PurePath

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from lifeos_ai.core.config import Settings, get_settings
from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.knowledge import (
    DocumentResponse, KnowledgeAnswer, KnowledgeEvaluationRequest,
    KnowledgeEvaluationResponse, KnowledgeQueryRequest,
)
from lifeos_ai.services.document_parser import (
    DocumentParseError, MAX_UPLOAD_BYTES, chunk_text, extract_text,
)
from lifeos_ai.services.knowledge_embeddings import EmbeddingUnavailable, OllamaEmbeddings
from lifeos_ai.services.knowledge_rag import AnswerUnavailable, KnowledgeRag
from lifeos_ai.services.knowledge_store import KnowledgeStore

router = APIRouter(
    prefix="/internal/v1/knowledge",
    tags=["personal-knowledge"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.post("/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    user_id: int,
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
):
    if user_id < 1:
        raise HTTPException(status_code=422, detail="Invalid user.")
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Documents must be 10 MB or smaller.")
    filename = PurePath((file.filename or "document.txt").replace("\\\\", "/")).name[:255]
    try:
        extracted, content_type = extract_text(filename, data)
        chunks = chunk_text(extracted)
        vectors = await OllamaEmbeddings(settings).embed([chunk.content for chunk in chunks])
        result = KnowledgeStore().create_document(
            user_id, filename, filename.rsplit(".", 1)[0], content_type,
            hashlib.sha256(data).hexdigest(), chunks, vectors,
        )
        return DocumentResponse(**result)
    except DocumentParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except EmbeddingUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(user_id: int):
    try:
        return [DocumentResponse(**row) for row in KnowledgeStore().list_documents(user_id)]
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, user_id: int):
    try:
        if not KnowledgeStore().delete_document(user_id, document_id):
            raise HTTPException(status_code=404, detail="Document not found.")
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/query", response_model=KnowledgeAnswer)
async def query_knowledge(
    user_id: int, request: KnowledgeQueryRequest, settings: Settings = Depends(get_settings)
):
    try:
        rag = KnowledgeRag(settings)
        if request.multi_hop:
            return await rag.ask_multi_hop(user_id, request)
        return await rag.ask(user_id, request)
    except (EmbeddingUnavailable, AnswerUnavailable) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/evaluate", response_model=KnowledgeEvaluationResponse)
def evaluate_knowledge(request: KnowledgeEvaluationRequest):
    recall_scores = []
    cited = 0
    supported = 0
    for case in request.cases:
        expected = set(case.expected_document_ids)
        retrieved = set(case.retrieved_document_ids)
        if expected:
            recall_scores.append(len(expected & retrieved) / len(expected))
        cited += int(case.answer_has_citations)
        supported += int(case.answer_supported)
    count = len(request.cases)
    return KnowledgeEvaluationResponse(
        case_count=count,
        recall_at_k=round(sum(recall_scores) / len(recall_scores), 4) if recall_scores else 0.0,
        citation_rate=round(cited / count, 4),
        support_rate=round(supported / count, 4),
        notes=[
            "Metrics are computed from supplied labelled cases; they are only as reliable as the labels.",
            "This endpoint does not judge semantic correctness automatically.",
        ],
    )
