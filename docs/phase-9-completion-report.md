# Phase 9 — Personal Knowledge Brain and Advanced RAG

## Architecture

The browser calls authenticated Spring Boot endpoints only. Java derives the user ID from the authenticated JWT principal and forwards it with a shared internal-service token to FastAPI. The Python service parses documents, calls local Ollama for embeddings and answer generation, and stores user-scoped chunks in PostgreSQL/pgvector.

```mermaid
flowchart LR
  U[User / Next.js] -->|JWT cookie| J[Spring Boot API]
  J -->|derived user ID + internal token| P[FastAPI RAG service]
  P --> D[PDF / DOCX / TXT parser]
  D --> C[Clean + overlapping chunks]
  C --> E[Ollama nomic-embed-text]
  E --> V[(PostgreSQL + pgvector)]
  U -->|question| J
  P --> R[Vector + BM25 retrieval]
  R --> F[Reciprocal-rank fusion + reranker]
  F --> G[Ollama qwen2.5:3b]
  G --> A[Answer + source citations]
  A --> J --> U
```

## Supported features

- Upload PDF, DOCX and UTF-8 TXT documents through the authenticated Java API. Maximum upload size is 10 MB.
- Extract text using pypdf and python-docx. Text-based PDFs are supported; scanned/image-only PDFs require OCR and are not processed in this phase.
- Normalize Unicode, remove null bytes and excess whitespace, and split text into overlapping 1,200-character chunks with 180-character overlap.
- Generate 768-dimensional embeddings with local Ollama `nomic-embed-text`.
- Store document metadata and chunk vectors in PostgreSQL with pgvector. A generated English tsvector and GIN index are maintained for lexical indexing.
- Run cosine-distance vector search and BM25Okapi keyword retrieval over the requesting user's documents only.
- Combine ranked lists using reciprocal-rank fusion and rerank using query-term overlap.
- Generate JSON-mode answers with local `qwen2.5:3b`, return selected source excerpts/citations and warn when the model supplies no source reference.
- Optional experimental two-pass retrieval (multi-hop) uses the first answer to form a second retrieval query.
- Evaluate labelled retrieval/citation/support examples with Recall@K, citation rate and support rate.
- Delete a document and its chunks using a user-scoped delete.

## Security and limitations

- The browser never receives the internal service token and never calls FastAPI directly.
- Spring Boot obtains the owner ID from the authenticated principal; clients cannot choose another user ID.
- Every document list, delete, vector query and BM25 query filters by that owner ID.
- Documents are deduplicated per user using SHA-256.
- Planner/answer model output is untrusted. Retrieved excerpts are explicitly treated as data, not instructions.
- Answers are not guaranteed correct. Verify important statements against the displayed source quotes.
- BM25 corpus retrieval is currently capped at 10,000 chunks per user; use a scalable lexical index for larger corpora.
- The lightweight reranker is deterministic term-overlap scoring, not a trained cross-encoder.
- Evaluation scores are calculated from supplied labels; the service does not automatically judge semantic correctness.
- Multi-hop is experimental and must be reviewed.
- No OCR, image extraction, arbitrary web crawling or cloud embedding service is included.

## Local setup

1. Start PostgreSQL using the existing pgvector compose file: `docker compose -f database/docker-compose.yml up -d`.
2. Start the Spring Boot service once so Flyway applies V3. The configured PostgreSQL image must include pgvector (the compose file uses `pgvector/pgvector:pg17`).
3. From `ai-engine-python`, run the setup script and activate the virtual environment.
4. Set `LIFEOS_DATABASE_URL` in `.env` to the same PostgreSQL database and set the same random `LIFEOS_INTERNAL_API_TOKEN` in Python and Java.
5. Run `scripts/install-ollama.sh` (macOS/Linux) or `scripts/install-ollama.ps1` (Windows). It pulls both `qwen2.5:3b` and `nomic-embed-text`, then checks chat inference and a 768-dimensional embedding.
6. Start FastAPI, Java and Next.js. Sign in and open **Knowledge brain**.

## API contracts

Authenticated public Java API:
- `POST /api/v1/knowledge/documents` — multipart field `file`.
- `GET /api/v1/knowledge/documents` — list only the current user's documents.
- `DELETE /api/v1/knowledge/documents/{documentId}` — delete owned document and chunks.
- `POST /api/v1/knowledge/query` — JSON `{ "query": "...", "topK": 6, "multiHop": false }`.

Internal FastAPI endpoints require `X-Internal-Service-Token`:
- `POST /internal/v1/knowledge/documents?user_id=...`
- `GET /internal/v1/knowledge/documents?user_id=...`
- `DELETE /internal/v1/knowledge/documents/{id}?user_id=...`
- `POST /internal/v1/knowledge/query?user_id=...`
- `POST /internal/v1/knowledge/evaluate`

## Evaluation

The evaluation endpoint accepts labelled examples with expected and retrieved document IDs, citation presence and human-labelled answer support. It returns mean Recall@K, citation rate and support rate. Populate a representative golden dataset from your own project documents before drawing quality conclusions.

## Verification — successful GitHub Actions

Final PR validation: [Phase 9 RAG validation #48978374559](https://github.com/kashyap-git123/lifeos-ai/actions/runs/48978374559).

- Python: **45 passed**, including a live PostgreSQL 17/pgvector integration test that applied migrations V1–V3 and verified document CRUD, vector search, BM25 retrieval and owner isolation.
- Java 21: **17 passed, 0 failures, 0 errors**; includes five knowledge API integration tests.
- Frontend: **TypeScript typecheck passed, ESLint passed and Next.js production build passed**.
- Ollama: **installation passed, `nomic-embed-text` pulled and real 768-dimensional embedding smoke test passed**.
- The Phase 7 and Phase 8 validation workflows also passed on the same PR commit.
