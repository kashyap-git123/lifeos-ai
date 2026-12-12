# Phase 10 — Personal AI Memory

## Scope delivered

- Persistent user-owned conversations and messages in PostgreSQL.
- Short-term context: the latest 12 messages in the active conversation are included in assistant context.
- Long-term, semantic and episodic memory records with category, confidence, active state and source links.
- Automatic extraction from user-authored messages using the local Ollama JSON-mode model.
- Semantic vector retrieval using the existing 768-dimensional `nomic-embed-text` embeddings, combined with lexical term overlap.
- Retrieved memories are added as context to local-model responses; memory text is explicitly treated as untrusted data.
- Manual memory creation, editing, deactivation and permanent deletion.
- Conversation deletion cascades to messages and memories extracted from those messages.
- Authenticated Next.js memory workspace and Postman collection.
- Flyway V4 migration, API documentation and automated Python/Java/Frontend validation workflows.

## Architecture and security

The browser communicates only with Spring Boot. The Java gateway derives the owner ID from the authenticated principal and appends it to internal Python requests. Python endpoints require the server-to-server internal token. The token is never exposed to the browser.

Every conversation/message/memory query includes the owner ID. Composite foreign keys prevent a message or memory source from being associated with a different user's conversation. User deletion cascades through memory data. pgvector retrieval is filtered by owner before ranking.

Automatic extraction is best-effort and conservative. The local model is instructed not to store sensitive categories or credentials; deterministic checks reject common credential patterns and sensitive categories. This is not a perfect sensitive-data classifier, so users should review saved items. Users can deactivate or permanently delete memories.

## API

See [Phase 10 Memory API](api-design/phase-10-memory-api.md). Public gateway routes are under `/api/v1/memory`.

## Validation

The Phase 10 workflow runs Python unit/API tests and live PostgreSQL 17/pgvector integration tests, Java 21 Spring integration tests, and frontend typecheck/lint/production build. Final Phase 10 validation passed on commit `edf404b49e67dc9f08a607dbe11103c41403fc15` (workflow run [48979581565](https://github.com/kashyap-git123/lifeos-ai/actions/runs/48979581565)): Python **54 passed** with live PostgreSQL 17/pgvector migrations and memory owner-isolation integration; Java **22 tests passed, 0 failures**; frontend TypeScript typecheck, ESLint and Next.js production build all passed. Phase 9 regression Python tests also passed with V4 applied.

## Local setup

1. Pull the latest `main` after Phase 10 is merged.
2. Start PostgreSQL using the existing database Compose file; Flyway applies V4 automatically when the Java service starts.
3. Ensure `LIFEOS_DATABASE_URL`, `LIFEOS_INTERNAL_API_TOKEN`, and Ollama settings are configured consistently for the Java and Python services.
4. Ensure Ollama has the configured chat model and `nomic-embed-text` embedding model.
5. Start Python, Java and Next.js; sign in and open **Personal memory**.
6. Create a conversation, send a message containing an explicit preference or project fact, and review the saved memories panel.
7. Try search, edit and delete operations. Use the Postman collection at `backend-java/postman/LifeOS-Phase10-Memory.postman_collection.json` for API checks.

## Known limitations

- Short-term conversation context is a fixed recent-message window, not a learned context compression system.
- Extraction quality depends on the local chat model and may miss or misclassify information.
- Sensitive-data filtering is defense-in-depth, not a guarantee; do not use this as a password or secrets vault.
- Semantic retrieval requires the local embedding model. Assistant replies require the configured local chat model.
- No cross-conversation summarization, decay/reinforcement policy, memory conflict resolution, or user-facing retention scheduler is included in this phase.
