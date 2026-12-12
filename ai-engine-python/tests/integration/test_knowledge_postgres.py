"""Runs against the pgvector PostgreSQL service in the Phase 9 CI workflow."""
import os
from datetime import datetime, timezone

import pytest

from lifeos_ai.services.document_parser import ParsedChunk
from lifeos_ai.services.knowledge_store import KnowledgeStore, connection

pytestmark = pytest.mark.skipif(
    not os.getenv("LIFEOS_DATABASE_URL"), reason="Requires the Phase 9 PostgreSQL/pgvector service"
)


def test_document_crud_and_search_are_isolated_by_user():
    store = KnowledgeStore()
    with connection() as conn:
        users = []
        for suffix in ("rag-test-a", "rag-test-b"):
            row = conn.execute(
                """INSERT INTO users(email,password_hash,full_name,created_at,updated_at)
                   VALUES (%s,'test-hash','RAG Test',%s,%s) RETURNING id""",
                (f"{suffix}@example.test", datetime.now(timezone.utc), datetime.now(timezone.utc)),
            ).fetchone()
            users.append(row["id"])
    user_a, user_b = users
    vector = [1.0] + [0.0] * 767
    chunks = [ParsedChunk("pgvector semantic search and hybrid retrieval", None, 0)]
    try:
        document = store.create_document(
            user_a, "private.txt", "Private notes", "text/plain", "a" * 64, chunks, [vector]
        )
        other = store.create_document(
            user_b, "other.txt", "Other notes", "text/plain", "b" * 64, chunks, [vector]
        )
        assert len(store.list_documents(user_a)) == 1
        assert store.list_documents(user_a)[0]["id"] == document["id"]
        assert store.vector_search(user_a, vector, 5)[0]["document_id"] == document["id"]
        assert store.keyword_search(user_a, "pgvector retrieval", 5)[0]["document_id"] == document["id"]
        assert store.vector_search(user_a, vector, 5)[0]["document_id"] != other["id"]
        assert store.delete_document(user_a, document["id"]) is True
        assert store.delete_document(user_a, other["id"]) is False
    finally:
        with connection() as conn:
            conn.execute("DELETE FROM users WHERE id = ANY(%s)", (users,))
