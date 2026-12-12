"""PostgreSQL/pgvector persistence and user-scoped hybrid retrieval."""
import json
import os
import re
from contextlib import contextmanager
from typing import Any

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from rank_bm25 import BM25Okapi

from lifeos_ai.core.config import get_settings
from lifeos_ai.schemas.knowledge import Citation
from lifeos_ai.services.document_parser import ParsedChunk


def database_url() -> str:
    value = get_settings().database_url or os.getenv("LIFEOS_DATABASE_URL")
    if not value:
        raise RuntimeError("LIFEOS_DATABASE_URL must be configured for the knowledge base.")
    return value


@contextmanager
def connection():
    with psycopg.connect(database_url(), row_factory=dict_row) as conn:
        register_vector(conn)
        yield conn


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]{2,}", text.lower())


class KnowledgeStore:
    def create_document(
        self, user_id: int, filename: str, title: str, content_type: str,
        sha256: str, chunks: list[ParsedChunk], embeddings: list[list[float]],
    ) -> dict[str, Any]:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunk and embedding counts do not match.")
        with connection() as conn:
            existing = conn.execute(
                "SELECT id, filename, title, content_type, status, chunk_count, created_at "
                "FROM knowledge_documents WHERE user_id=%s AND sha256=%s",
                (user_id, sha256),
            ).fetchone()
            if existing:
                existing["duplicate"] = True
                return existing
            document = conn.execute(
                """INSERT INTO knowledge_documents
                   (user_id, filename, title, content_type, sha256, status, chunk_count)
                   VALUES (%s,%s,%s,%s,%s,'READY',%s)
                   RETURNING id, filename, title, content_type, status, chunk_count, created_at""",
                (user_id, filename, title, content_type, sha256, len(chunks)),
            ).fetchone()
            for chunk, vector in zip(chunks, embeddings, strict=True):
                conn.execute(
                    """INSERT INTO knowledge_chunks
                       (document_id,user_id,chunk_index,content,embedding,metadata)
                       VALUES (%s,%s,%s,%s,%s,%s::jsonb)""",
                    (document["id"], user_id, chunk.chunk_index, chunk.content, Vector(vector),
                     json.dumps({"page": chunk.page})),
                )
            return document

    def list_documents(self, user_id: int) -> list[dict[str, Any]]:
        with connection() as conn:
            return conn.execute(
                """SELECT id, filename, title, content_type, status, chunk_count, created_at
                   FROM knowledge_documents WHERE user_id=%s ORDER BY created_at DESC""",
                (user_id,),
            ).fetchall()

    def delete_document(self, user_id: int, document_id: int) -> bool:
        with connection() as conn:
            result = conn.execute(
                "DELETE FROM knowledge_documents WHERE id=%s AND user_id=%s",
                (document_id, user_id),
            )
            return result.rowcount > 0

    def vector_search(self, user_id: int, query_vector: list[float], limit: int) -> list[dict]:
        query_embedding = Vector(query_vector)
        with connection() as conn:
            return conn.execute(
                """SELECT c.id AS chunk_id,c.document_id,c.chunk_index,c.content,c.metadata,
                          d.filename,d.title,1-(c.embedding <=> %s) AS vector_score
                   FROM knowledge_chunks c JOIN knowledge_documents d ON d.id=c.document_id
                   WHERE c.user_id=%s AND d.user_id=%s
                   ORDER BY c.embedding <=> %s LIMIT %s""",
                (query_embedding, user_id, user_id, query_embedding, limit),
            ).fetchall()

    def keyword_search(self, user_id: int, query: str, limit: int) -> list[dict]:
        """BM25Okapi ranking over this user's chunks; corpus never crosses user boundaries."""
        with connection() as conn:
            rows = conn.execute(
                """SELECT c.id AS chunk_id,c.document_id,c.chunk_index,c.content,c.metadata,
                          d.filename,d.title
                   FROM knowledge_chunks c JOIN knowledge_documents d ON d.id=c.document_id
                   WHERE c.user_id=%s AND d.user_id=%s
                   ORDER BY c.document_id,c.chunk_index LIMIT 10000""",
                (user_id, user_id),
            ).fetchall()
        if not rows:
            return []
        tokenized = [(row, _tokens(row["content"])) for row in rows]
        tokenized = [(row, tokens) for row, tokens in tokenized if tokens]
        query_terms = _tokens(query)
        if not query_terms or not tokenized:
            return []
        corpus = [tokens for _, tokens in tokenized]
        scores = BM25Okapi(corpus).get_scores(query_terms)
        ranked = sorted(zip(tokenized, scores, strict=True), key=lambda pair: pair[1], reverse=True)
        return [
            dict(row, keyword_score=float(score))
            for (row, tokens), score in ranked
            if set(query_terms).intersection(tokens)
        ][:limit]


def reciprocal_rank_fusion(
    vector_rows: list[dict], keyword_rows: list[dict], limit: int = 30
) -> list[dict]:
    fused: dict[int, dict] = {}
    for rows in (vector_rows, keyword_rows):
        for rank, row in enumerate(rows, start=1):
            chunk_id = int(row["chunk_id"])
            if chunk_id not in fused:
                fused[chunk_id] = dict(row, rrf_score=0.0)
            fused[chunk_id]["rrf_score"] += 1.0 / (60 + rank)
    return sorted(fused.values(), key=lambda item: item["rrf_score"], reverse=True)[:limit]


def rerank(query: str, rows: list[dict], limit: int) -> list[dict]:
    terms = set(_tokens(query))
    for row in rows:
        content_terms = set(_tokens(row["content"]))
        overlap = len(terms & content_terms) / max(len(terms), 1)
        row["rerank_score"] = 0.75 * row["rrf_score"] + 0.25 * overlap
    return sorted(rows, key=lambda item: item["rerank_score"], reverse=True)[:limit]


def to_citations(rows: list[dict]) -> list[Citation]:
    citations = []
    for source_index, row in enumerate(rows, start=1):
        metadata = row.get("metadata") or {}
        citations.append(Citation(
            source_index=source_index,
            document_id=int(row["document_id"]),
            filename=row["filename"],
            title=row["title"],
            chunk_id=int(row["chunk_id"]),
            chunk_index=int(row["chunk_index"]),
            page=metadata.get("page"),
            quote=row["content"][:700],
            relevance=round(float(row.get("rerank_score", row.get("rrf_score", 0))), 6),
        ))
    return citations
