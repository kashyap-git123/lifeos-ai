"""User-scoped PostgreSQL persistence for conversations and personal memories."""
import json
import re
from contextlib import contextmanager
from typing import Any

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from lifeos_ai.services.knowledge_store import database_url


@contextmanager
def memory_connection():
    with psycopg.connect(database_url(), row_factory=dict_row) as conn:
        register_vector(conn)
        yield conn


class MemoryStore:
    def create_conversation(self, user_id: int, title: str) -> dict[str, Any]:
        with memory_connection() as conn:
            return conn.execute(
                """INSERT INTO conversations(user_id,title) VALUES (%s,%s)
                   RETURNING id,title,created_at,updated_at""", (user_id, title)
            ).fetchone()

    def list_conversations(self, user_id: int) -> list[dict[str, Any]]:
        with memory_connection() as conn:
            return conn.execute(
                """SELECT id,title,created_at,updated_at FROM conversations
                   WHERE user_id=%s ORDER BY updated_at DESC,id DESC""", (user_id,)
            ).fetchall()

    def conversation_exists(self, user_id: int, conversation_id: int) -> bool:
        with memory_connection() as conn:
            return conn.execute(
                "SELECT 1 FROM conversations WHERE id=%s AND user_id=%s",
                (conversation_id, user_id),
            ).fetchone() is not None

    def add_message(self, user_id: int, conversation_id: int, role: str, content: str) -> dict:
        with memory_connection() as conn:
            row = conn.execute(
                """INSERT INTO conversation_messages(conversation_id,user_id,role,content)
                   SELECT id,user_id,%s,%s FROM conversations WHERE id=%s AND user_id=%s
                   RETURNING id,role,content,created_at""",
                (role, content, conversation_id, user_id),
            ).fetchone()
            if row:
                conn.execute(
                    "UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=%s AND user_id=%s",
                    (conversation_id, user_id),
                )
            return row

    def list_messages(self, user_id: int, conversation_id: int, limit: int = 100) -> list[dict]:
        with memory_connection() as conn:
            return conn.execute(
                """SELECT id,role,content,created_at FROM (
                     SELECT id,role,content,created_at FROM conversation_messages
                     WHERE user_id=%s AND conversation_id=%s ORDER BY created_at DESC,id DESC LIMIT %s
                   ) recent ORDER BY created_at,id""",
                (user_id, conversation_id, limit),
            ).fetchall()

    def create_memory(self, user_id: int, content: str, memory_type: str,
                      memory_scope: str, embedding: list[float] | None,
                      confidence: float = 0.7, source_conversation_id: int | None = None) -> dict:
        with memory_connection() as conn:
            return conn.execute(
                """INSERT INTO personal_memories
                   (user_id,memory_type,memory_scope,content,embedding,confidence,source_conversation_id)
                   VALUES (%s,%s,%s,%s,%s,%s,%s)
                   RETURNING id,memory_type,memory_scope,content,confidence,active,created_at,updated_at""",
                (user_id, memory_type, memory_scope, content,
                 Vector(embedding) if embedding is not None else None,
                 confidence, source_conversation_id),
            ).fetchone()

    def list_memories(self, user_id: int) -> list[dict]:
        with memory_connection() as conn:
            return conn.execute(
                """SELECT id,memory_type,memory_scope,content,confidence,active,created_at,updated_at
                   FROM personal_memories WHERE user_id=%s ORDER BY updated_at DESC,id DESC""",
                (user_id,),
            ).fetchall()

    def update_memory(self, user_id: int, memory_id: int, changes: dict,
                      embedding: list[float] | None = None) -> dict | None:
        allowed = {"content", "memory_type", "memory_scope", "active"}
        updates = {key: value for key, value in changes.items() if key in allowed and value is not None}
        if embedding is not None and "content" in updates:
            updates["embedding"] = Vector(embedding)
        if not updates:
            with memory_connection() as conn:
                return conn.execute(
                    """SELECT id,memory_type,memory_scope,content,confidence,active,created_at,updated_at
                       FROM personal_memories WHERE id=%s AND user_id=%s""",
                    (memory_id, user_id),
                ).fetchone()
        assignments = ",".join(f"{key}=%s" for key in updates)
        with memory_connection() as conn:
            return conn.execute(
                f"""UPDATE personal_memories SET {assignments},updated_at=CURRENT_TIMESTAMP
                    WHERE id=%s AND user_id=%s
                    RETURNING id,memory_type,memory_scope,content,confidence,active,created_at,updated_at""",
                (*updates.values(), memory_id, user_id),
            ).fetchone()

    def delete_memory(self, user_id: int, memory_id: int) -> bool:
        with memory_connection() as conn:
            result = conn.execute(
                "DELETE FROM personal_memories WHERE id=%s AND user_id=%s", (memory_id, user_id)
            )
            return result.rowcount > 0

    def search_memories(self, user_id: int, query: str, embedding: list[float], limit: int) -> list[dict]:
        terms = set(re.findall(r"[a-z0-9]{2,}", query.lower()))
        with memory_connection() as conn:
            vector_rows = conn.execute(
                """SELECT id,memory_type,memory_scope,content,confidence,active,created_at,updated_at,
                          1-(embedding <=> %s) AS score
                   FROM personal_memories WHERE user_id=%s AND active=TRUE AND embedding IS NOT NULL
                   ORDER BY embedding <=> %s LIMIT %s""",
                (Vector(embedding), user_id, Vector(embedding), limit * 3),
            ).fetchall()
            lexical_rows = conn.execute(
                """SELECT id,memory_type,memory_scope,content,confidence,active,created_at,updated_at
                   FROM personal_memories WHERE user_id=%s AND active=TRUE
                   AND content ILIKE %s ORDER BY updated_at DESC LIMIT %s""",
                (user_id, "%" + query[:80] + "%", limit * 3),
            ).fetchall()
        merged = {row["id"]: dict(row, score=float(row.get("score", 0))) for row in vector_rows}
        for row in lexical_rows:
            item = merged.setdefault(row["id"], dict(row, score=0.0))
            content_terms = set(re.findall(r"[a-z0-9]{2,}", row["content"].lower()))
            item["score"] += 0.2 + 0.1 * len(terms & content_terms)
        return sorted(merged.values(), key=lambda row: row["score"], reverse=True)[:limit]
