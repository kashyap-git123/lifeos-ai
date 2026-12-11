# Phase 10 API — Personal AI Memory

All public routes require a Java JWT. Java derives user_id from the authenticated principal and sends trusted user context to Python using the internal service token.

- POST /api/v1/memory/conversations — create a conversation.
- GET /api/v1/memory/conversations — list the caller's conversations.
- GET /api/v1/memory/conversations/{id} — conversation and message history.
- DELETE /api/v1/memory/conversations/{id} — delete history.
- POST /api/v1/memory/conversations/{id}/messages — persist user/assistant messages and attempt conservative memory extraction.
- GET /api/v1/memory/memories — list active memories.
- POST /api/v1/memory/memories/recall — retrieve semantic memories.
- PUT /api/v1/memory/memories/{id} — explicitly update a memory.
- DELETE /api/v1/memory/memories/{id} — permanently delete a memory.

Memory types: SHORT_TERM, LONG_TERM, SEMANTIC and EPISODIC. Conversation context is limited to the latest 12 messages for short-term recall. Long-term, semantic and episodic memories are embedded using the local Ollama embedding model and stored in pgvector. Model-assisted extraction is conservative and best-effort; users can inspect, edit and delete saved memories. It is not a guarantee of perfect sensitive-data classification.
