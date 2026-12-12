"""User-scoped conversation and memory persistence using PostgreSQL/pgvector."""
import re
from contextlib import contextmanager
from typing import Any
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from lifeos_ai.services.knowledge_store import database_url


@contextmanager
def connection():
    with psycopg.connect(database_url(), row_factory=dict_row) as conn:
        register_vector(conn)
        yield conn


class MemoryStore:
    def create_conversation(self, user_id: int, title: str) -> dict:
        with connection() as conn:
            return conn.execute(
                "INSERT INTO conversations(user_id,title) VALUES(%s,%s) RETURNING id,title,created_at,updated_at",
                (user_id, title),
            ).fetchone()

    def list_conversations(self, user_id: int) -> list[dict]:
        with connection() as conn:
            return conn.execute(
                "SELECT id,title,created_at,updated_at FROM conversations WHERE user_id=%s ORDER BY updated_at DESC,id DESC",
                (user_id,),
            ).fetchall()

    def conversation_exists(self, user_id: int, conversation_id: int) -> bool:
        with connection() as conn:
            return conn.execute("SELECT 1 FROM conversations WHERE id=%s AND user_id=%s",
                                (conversation_id, user_id)).fetchone() is not None

    def add_message(self, user_id: int, conversation_id: int, role: str, content: str) -> dict | None:
        with connection() as conn:
            row = conn.execute(
                """INSERT INTO messages(conversation_id,user_id,role,content)
                   SELECT id,user_id,%s,%s FROM conversations WHERE id=%s AND user_id=%s
                   RETURNING id,role,content,created_at""",
                (role, content, conversation_id, user_id),
            ).fetchone()
            if row:
                conn.execute(
                    """UPDATE conversations SET updated_at=CURRENT_TIMESTAMP,
                       title=CASE WHEN title='New conversation' AND %s='USER' THEN left(%s,70) ELSE title END
                       WHERE id=%s AND user_id=%s""",
                    (role, content, conversation_id, user_id),
                )
            return row

    def list_messages(self, user_id: int, conversation_id: int, limit: int = 100) -> list[dict]:
        with connection() as conn:
            return conn.execute(
                """SELECT id,role,content,created_at FROM (
                     SELECT id,role,content,created_at FROM messages
                     WHERE user_id=%s AND conversation_id=%s ORDER BY created_at DESC,id DESC LIMIT %s
                   ) recent ORDER BY created_at,id""",
                (user_id, conversation_id, limit),
            ).fetchall()

    def create_memory(self, user_id: int, content: str, memory_type: str, category: str,
                      confidence: float, embedding: list[float], conversation_id: int | None = None,
                      message_id: int | None = None) -> dict:
        with connection() as conn:
            return conn.execute(
                """INSERT INTO memories(user_id,memory_type,content,category,confidence,embedding,
                                        source_conversation_id,source_message_id)
                   VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
                   RETURNING id,memory_type,content,category,confidence,active,created_at,updated_at""",
                (user_id, memory_type, content, category, confidence, Vector(embedding),
                 conversation_id, message_id),
            ).fetchone()

    def list_memories(self, user_id: int) -> list[dict]:
        with connection() as conn:
            return conn.execute(
                """SELECT id,memory_type,content,category,confidence,active,created_at,updated_at
                   FROM memories WHERE user_id=%s ORDER BY updated_at DESC,id DESC""", (user_id,)
            ).fetchall()

    def update_memory(self, user_id: int, memory_id: int, changes: dict,
                      embedding: list[float] | None = None) -> dict | None:
        allowed = {"content", "memory_type", "category", "confidence", "active"}
        values = {key: value for key, value in changes.items() if key in allowed and value is not None}
        if embedding is not None and "content" in values:
            values["embedding"] = Vector(embedding)
        if not values:
            return next((m for m in self.list_memories(user_id) if m["id"] == memory_id), None)
        assignments = ",".join(f"{key}=%s" for key in values)
        with connection() as conn:
            return conn.execute(
                f"""UPDATE memories SET {assignments},updated_at=CURRENT_TIMESTAMP
                    WHERE id=%s AND user_id=%s
                    RETURNING id,memory_type,content,category,confidence,active,created_at,updated_at""",
                (*values.values(), memory_id, user_id),
            ).fetchone()

    def delete_memory(self, user_id: int, memory_id: int) -> bool:
        with connection() as conn:
            return conn.execute("DELETE FROM memories WHERE id=%s AND user_id=%s",
                                (memory_id, user_id)).rowcount > 0

    def delete_conversation(self, user_id: int, conversation_id: int) -> bool:
        with connection() as conn:
            return conn.execute("DELETE FROM conversations WHERE id=%s AND user_id=%s",
                                (conversation_id, user_id)).rowcount > 0

    def search_memories(self, user_id: int, query: str, embedding: list[float], limit: int) -> list[dict]:
        terms = set(re.findall(r"[a-z0-9]{2,}", query.lower()))
        with connection() as conn:
            vector_rows = conn.execute(
                """SELECT id,memory_type,content,category,confidence,active,created_at,updated_at,
                          1-(embedding <=> %s) AS similarity
                   FROM memories WHERE user_id=%s AND active=TRUE
                     AND (expires_at IS NULL OR expires_at>CURRENT_TIMESTAMP) AND embedding IS NOT NULL
                   ORDER BY embedding <=> %s LIMIT %s""",
                (Vector(embedding), user_id, Vector(embedding), limit * 3),
            ).fetchall()
            lexical_rows = conn.execute(
                """SELECT id,memory_type,content,category,confidence,active,created_at,updated_at
                   FROM memories WHERE user_id=%s AND active=TRUE
                     AND (expires_at IS NULL OR expires_at>CURRENT_TIMESTAMP)
                   ORDER BY updated_at DESC LIMIT 500""", (user_id,)
            ).fetchall()
        merged = {row["id"]: dict(row, score=float(row.get("similarity", 0))) for row in vector_rows}
        for row in lexical_rows:
            content_terms = set(re.findall(r"[a-z0-9]{2,}", row["content"].lower()))
            overlap = len(terms & content_terms)
            if overlap:
                merged.setdefault(row["id"], dict(row, score=0.0))["score"] += 0.15 * overlap
        return sorted(merged.values(), key=lambda row: row["score"], reverse=True)[:limit]
