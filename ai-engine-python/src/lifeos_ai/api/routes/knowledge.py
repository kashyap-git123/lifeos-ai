import base64
import binascii

from fastapi import APIRouter, Depends, HTTPException

from lifeos_ai.core.security import require_internal_service_token
from lifeos_ai.schemas.knowledge import (
    DocumentUploadRequest,
    KnowledgeQueryRequest,
    MultiHopRequest,
    RetrievalEvaluationRequest,
)
from lifeos_ai.services.knowledge import (
    answer_question,
    delete_document,
    evaluate_retrieval,
    ingest_document,
    list_documents,
    multi_hop,
    retrieve,
)

router = APIRouter(
    prefix="/internal/v1/knowledge",
    tags=["knowledge"],
    dependencies=[Depends(require_internal_service_token)],
)


@router.post("/documents")
def upload(request: DocumentUploadRequest):
    try:
        raw = base64.b64decode(request.contentBase64, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(422, "Invalid base64 file content") from exc
    return ingest_document(request.userContext.userId, request.filename, request.contentType, raw)


@router.get("/documents")
def documents(user_id: int):
    if user_id <= 0:
        raise HTTPException(422, "Invalid user")
    return {"documents": list_documents(user_id)}


@router.delete("/documents/{document_id}")
def delete(document_id: int, user_id: int):
    delete_document(user_id, document_id)
    return {"deleted": True}


@router.post("/search")
def search(request: KnowledgeQueryRequest):
    return {"results": retrieve(request.userContext.userId, request.query, request.limit)}


@router.post("/answer")
def answer(request: KnowledgeQueryRequest):
    return answer_question(request.userContext.userId, request.query, request.limit)


@router.post("/evaluate")
def evaluate(request: RetrievalEvaluationRequest):
    return evaluate_retrieval(request.cases)


@router.post("/multi-hop")
def multi_hop_route(request: MultiHopRequest):
    return multi_hop(request.userContext.userId, request.query, request.limit)
