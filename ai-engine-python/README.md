# LifeOS AI — Python AI Service

Internal FastAPI service. Spring Boot remains the public API and authentication authority. All AI endpoints require a shared internal service token.

## Local setup
1. Create and activate the virtual environment using scripts in `scripts/`.
2. Copy `.env.example` to `.env`; configure a random internal token and PostgreSQL connection.
3. Start the pgvector PostgreSQL service from `database/docker-compose.yml`.
4. Run Flyway migrations through the Java backend.
5. Install Ollama and run `ollama pull qwen2.5:3b` and `ollama pull nomic-embed-text`.
6. Start the API with `bash scripts/run.sh` (or `scripts/run.ps1` on Windows).

## Capabilities
- Health/readiness and internal task interpretation.
- Phase 8 local Ollama planner and planner evaluation.
- Phase 9 PDF, DOCX and TXT ingestion; text extraction and overlapping chunking; local embeddings; pgvector; semantic + BM25 hybrid retrieval; reciprocal-rank fusion; citations; retrieval evaluation and experimental multi-hop query expansion.
- Phase 10 private conversation history and short/long/semantic/episodic memory with user-scoped retrieval, explicit update/delete and conservative model-assisted memory extraction.

## Security and data handling
The Java backend authenticates the user and derives the database user ID from the authenticated principal. Python accepts that ID only in internal requests authenticated by `X-Internal-Service-Token`; do not expose internal routes publicly. Every database query filters by user_id. Never send document or memory content to a hosted model. Ollama runs locally. Uploaded PDF/DOCX/TXT files are limited to 20 MB. Scanned PDFs require OCR, which is not part of this phase.

## Testing
Run `bash scripts/test.sh` (or `scripts/test.ps1`). Tests include service, route and isolation coverage; live PostgreSQL and Ollama integration tests require the local dependencies.
