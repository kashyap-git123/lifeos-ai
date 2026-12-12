# Phase 10 — Personal AI Memory API

All browser traffic goes through the authenticated Spring Boot gateway at `/api/v1/memory`. Java derives the owner ID from the JWT principal and supplies it as an internal query parameter. Python endpoints require `X-Internal-Service-Token`; the token is never sent to the browser.

## Conversation endpoints
- `POST /conversations` — create a conversation with `{"title":"..." }`.
- `GET /conversations` — list the caller's conversations.
- `GET /conversations/{id}/messages` — retrieve message history.
- `POST /conversations/{id}/messages` — persist the user message, retrieve relevant memories, generate a local-model response, persist the assistant message, and attempt automatic memory extraction.
- `DELETE /conversations/{id}` — delete the conversation, its messages and memories linked to its messages.

## Memory endpoints
- `GET /memories` — list the caller's saved memories.
- `POST /memories` — manually create a memory.
- `POST /memories/search` — retrieve relevant memories using pgvector similarity plus lexical overlap.
- `PATCH /memories/{id}` — update content/type/category/confidence/active state. Content edits regenerate embeddings.
- `DELETE /memories/{id}` — permanently delete a memory.

## Memory semantics
- **Short-term memory:** the most recent 12 messages in the active conversation are supplied to the model.
- **Long-term memory:** user facts/preferences/goals that should persist across conversations.
- **Semantic memory:** stable facts, preferences and goals.
- **Episodic memory:** events and experiences.
- Extraction uses the local model's JSON mode and is best-effort. It is instructed to avoid sensitive categories and obvious secrets, but this is not a perfect classifier. Users can review, edit, deactivate or delete saved items.

## Privacy
- Every conversation/message/memory read, write, search and delete is scoped by the trusted owner ID.
- Composite foreign keys prevent a message or memory source from being attached to another user's conversation.
- Deleting a conversation cascades to its messages and linked extracted memories.
- Deleting a user cascades through all personal memory data.
- Retrieved memories and message history are untrusted context, not system instructions.
