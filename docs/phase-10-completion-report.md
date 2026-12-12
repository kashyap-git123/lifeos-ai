# Phase 10 — Personal AI Memory

## Implemented
- User-owned conversations and persistent message history.
- Short-term conversational context window (last 12 messages).
- Long-term, semantic and episodic memory records.
- Best-effort automatic memory extraction from user messages using local Ollama JSON mode.
- Semantic memory embeddings and pgvector recall.
- Explicit memory update and permanent deletion, plus conversation deletion.
- Authenticated Java API derives user identity; all Python storage queries scope by user_id.
- Memory UI, Postman collection, tests, Flyway V4 migration and API documentation.

## Local setup
1. Apply Flyway V3 and V4 migrations to PostgreSQL/pgvector.
2. Configure LIFEOS_DATABASE_URL and LIFEOS_EMBEDDING_MODEL=nomic-embed-text.
3. Ensure Ollama has both the chat model and embedding model pulled.
4. Start Python and Java services and execute the Phase 10 Postman collection.

## Privacy and limitations
Memory extraction is triggered by user message submission, but it is best-effort. The extraction prompt excludes sensitive personal data and obvious secrets, but this is not a guarantee. Users can inspect and delete memories. All memory and conversation queries are owner-scoped. Automated tests are included but were not executed in this remote GitHub editing session.
