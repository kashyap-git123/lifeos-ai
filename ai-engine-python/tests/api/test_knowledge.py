from datetime import datetime, timezone

from lifeos_ai.schemas.knowledge import KnowledgeAnswer


def test_knowledge_endpoints_require_internal_token(client):
    response = client.get("/internal/v1/knowledge/documents?user_id=1")
    assert response.status_code == 401


def test_knowledge_evaluation_reports_recall_citation_and_support(client):
    response = client.post(
        "/internal/v1/knowledge/evaluate",
        headers={"X-Internal-Service-Token": "test-internal-token"},
        json={"cases": [
            {"query": "What is RAG?", "expected_document_ids": [1, 2],
             "retrieved_document_ids": [1], "answer_has_citations": True, "answer_supported": True},
            {"query": "How does BM25 work?", "expected_document_ids": [3],
             "retrieved_document_ids": [3], "answer_has_citations": False, "answer_supported": False},
        ]},
    )
    assert response.status_code == 200
    assert response.json()["recall_at_k"] == 0.75
    assert response.json()["citation_rate"] == 0.5
    assert response.json()["support_rate"] == 0.5


def test_knowledge_query_schema_bounds_top_k():
    from lifeos_ai.schemas.knowledge import KnowledgeQueryRequest
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        KnowledgeQueryRequest(query="Explain vector search", top_k=99)
