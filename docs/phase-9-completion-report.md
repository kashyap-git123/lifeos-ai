# Phase 9 — Personal Knowledge Brain and Advanced RAG

## Implemented
- Owner-scoped PDF, DOCX and TXT ingestion through the authenticated Java API.
- File-size/type checks, extraction, whitespace cleanup and overlapping chunking.
- Local Ollama embeddings and pgvector storage with HNSW cosine index.
- Semantic retrieval, BM25 lexical retrieval, reciprocal-rank fusion and lexical coverage reranking.
- Source-grounded local LLM answers with stable document/chunk citations and abstention instructions.
- Retrieval evaluation metrics (MRR and Recall@K) for human-labelled test cases.
- Multi-hop query decomposition experiment with consolidated citations.
- Postman collection, API documentation, Flyway migration and configuration guide.

## Local setup
1. Start PostgreSQL using the pgvector Compose service and run Flyway migrations.
2. Install Ollama and run `ollama pull nomic-embed-text`.
3. Configure LIFEOS_DATABASE_URL, LIFEOS_EMBEDDING_MODEL=nomic-embed-text and LIFEOS_EMBEDDING_DIMENSIONS=768.
4. Start the Python and Java services and execute the Phase 9 Postman collection.

## Limitations
Automated tests are included in the repository work but have not been executed in this remote editing session. PDF text extraction does not OCR scanned images. BM25 is computed over a bounded per-user corpus (up to 1,000 chunks); larger corpora should move to a dedicated full-text index. Multi-hop is an experimental query-expansion path, not a fully autonomous reasoning agent.
