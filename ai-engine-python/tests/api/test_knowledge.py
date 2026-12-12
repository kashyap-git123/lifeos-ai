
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


def test_document_upload_parses_and_indexes_for_authenticated_internal_user(client, monkeypatch):
    from datetime import datetime, timezone

    class FakeEmbeddings:
        def __init__(self, _settings):
            pass

        async def embed(self, texts):
            assert texts and "LifeOS notes" in texts[0]
            return [[0.0] * 768]

    class FakeStore:
        def create_document(self, user_id, filename, title, content_type, sha256, chunks, vectors):
            assert user_id == 42
            assert filename == "notes.txt"
            assert len(chunks) == len(vectors) == 1
            return {
                "id": 5, "filename": filename, "title": title, "content_type": content_type,
                "status": "READY", "chunk_count": 1, "created_at": datetime.now(timezone.utc),
            }

    monkeypatch.setattr("lifeos_ai.api.routes.knowledge.OllamaEmbeddings", FakeEmbeddings)
    monkeypatch.setattr("lifeos_ai.api.routes.knowledge.KnowledgeStore", FakeStore)
    response = client.post(
        "/internal/v1/knowledge/documents?user_id=42",
        headers={"X-Internal-Service-Token": "test-internal-token"},
        files={"file": ("../notes.txt", b"LifeOS notes about RAG", "text/plain")},
    )
    assert response.status_code == 201
    assert response.json()["filename"] == "notes.txt"
    assert response.json()["chunk_count"] == 1
