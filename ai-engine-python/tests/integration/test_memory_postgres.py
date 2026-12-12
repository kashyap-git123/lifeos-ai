"""PostgreSQL/pgvector integration tests for conversation and memory ownership."""
import os
from datetime import datetime, timezone
import pytest

from lifeos_ai.services.memory_store import MemoryStore, connection

pytestmark = pytest.mark.skipif(
    not os.getenv("LIFEOS_DATABASE_URL"), reason="Requires PostgreSQL/pgvector integration service"
)


def test_conversations_messages_and_memory_retrieval_are_user_isolated():
    store = MemoryStore()
    now = datetime.now(timezone.utc)
    with connection() as conn:
        users = []
        for suffix in ("memory-owner-a", "memory-owner-b"):
            row = conn.execute(
                """INSERT INTO users(email,password_hash,full_name,created_at,updated_at)
                   VALUES(%s,'test-hash','Memory Test',%s,%s) RETURNING id""",
                (f"{suffix}@example.test", now, now),
            ).fetchone()
            users.append(row["id"])
    owner_a, owner_b = users
    vector = [1.0] + [0.0] * 767
    vector_other = [0.0, 1.0] + [0.0] * 766
    try:
        conversation_a = store.create_conversation(owner_a, "Owner A")
        conversation_b = store.create_conversation(owner_b, "Owner B")
        store.add_message(owner_a, conversation_a["id"], "USER", "I prefer concise answers.")
        store.add_message(owner_b, conversation_b["id"], "USER", "Private other-user note.")
        memory_a = store.create_memory(owner_a, "User prefers concise answers", "SEMANTIC",
                                       "preference", 0.9, vector, conversation_a["id"])
        store.create_memory(owner_b, "Other user private note", "SEMANTIC",
                            "general", 0.9, vector_other, conversation_b["id"])

        assert store.conversation_exists(owner_a, conversation_a["id"])
        assert not store.conversation_exists(owner_b, conversation_a["id"])
        assert len(store.list_messages(owner_a, conversation_a["id"])) == 1
        assert store.list_messages(owner_b, conversation_a["id"]) == []
        assert [row["id"] for row in store.list_memories(owner_a)] == [memory_a["id"]]
        results = store.search_memories(owner_a, "concise answers", vector, 5)
        assert results and all(row["id"] == memory_a["id"] for row in results)
        assert store.delete_memory(owner_b, memory_a["id"]) is False
        assert store.delete_memory(owner_a, memory_a["id"]) is True
    finally:
        with connection() as conn:
            conn.execute("DELETE FROM users WHERE id = ANY(%s)", (users,))
