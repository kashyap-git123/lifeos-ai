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
    vector_two = [0.0, 1.0] + [0.0] * 766
    vector_three = [0.0, 0.0, 1.0] + [0.0] * 765
    chunks = [ParsedChunk("pgvector semantic search and hybrid retrieval", None, 0)]
    created_ids = []
    try:
        first = store.create_document(
            user_a, "private.txt", "Private notes", "text/plain", "a" * 64, chunks, [vector]
        )
        created_ids.append(first["id"])
        second = store.create_document(
            user_a, "unrelated-one.txt", "Unrelated one", "text/plain", "c" * 64,
            [ParsedChunk("Gardening flowers and soil", None, 0)], [vector_two]
        )
        created_ids.append(second["id"])
        third = store.create_document(
            user_a, "unrelated-two.txt", "Unrelated two", "text/plain", "d" * 64,
            [ParsedChunk("Travel itinerary and hotel booking", None, 0)], [vector_three]
        )
        created_ids.append(third["id"])
        other = store.create_document(
            user_b, "other.txt", "Other notes", "text/plain", "b" * 64, chunks, [vector]
        )
        created_ids.append(other["id"])

        assert len(store.list_documents(user_a)) == 3
        assert store.list_documents(user_a)[0]["id"] in created_ids
        assert store.vector_search(user_a, vector, 5)[0]["document_id"] == first["id"]
        assert store.keyword_search(user_a, "pgvector retrieval", 5)[0]["document_id"] == first["id"]
        # BM25 must still return matching terms for a one-document user corpus.
        assert store.keyword_search(user_b, "pgvector retrieval", 5)[0]["document_id"] == other["id"]
        assert all(row["document_id"] != other["id"] for row in store.vector_search(user_a, vector, 5))
        assert store.delete_document(user_a, first["id"]) is True
        assert store.delete_document(user_a, other["id"]) is False
    finally:
        with connection() as conn:
            conn.execute("DELETE FROM users WHERE id = ANY(%s)", (users,))
