# Phase 9 API — Personal Knowledge Brain

All public endpoints require a valid Java JWT. Java resolves the authenticated account and injects its database user ID into the trusted internal Python request; clients cannot choose a user ID.

- POST /api/v1/knowledge/documents — multipart PDF, DOCX or TXT upload (20 MB max).
- GET /api/v1/knowledge/documents — list only the caller's documents.
- DELETE /api/v1/knowledge/documents/{id} — delete document and cascading chunks/vectors, owner-scoped.
- POST /api/v1/knowledge/search — hybrid semantic + BM25 retrieval with reranking.
- POST /api/v1/knowledge/answer — local LLM answer with source citations.
- POST /api/v1/knowledge/multi-hop — query decomposition experiment and consolidated source citations.

The Python service requires PostgreSQL/pgvector and local Ollama embedding model `nomic-embed-text`. Configure LIFEOS_DATABASE_URL, LIFEOS_EMBEDDING_MODEL and LIFEOS_EMBEDDING_DIMENSIONS=768. The LLM answer path uses the Phase 8 local model gateway. Source text is treated as untrusted prompt data. No document text is sent to a hosted API.
