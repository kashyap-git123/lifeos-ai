# Phase 10 — Personal AI Memory API

All routes are exposed through the authenticated Spring Boot gateway under `/api/v1/memory`. The Python endpoints are internal-only and require `X-Internal-Service-Token`. Java derives `user_id` from the authenticated principal; clients cannot select an owner ID.

## Conversations
- `POST /conversations` — create a conversation; JSON `{"title":"..."}`.
- `GET /conversations` — list the caller's conversations.
- `GET /conversations/{id}/messages` — retrieve the caller's messages.
- `POST /conversations/{id}/messages` — persist a user message, generate and persist an assistant reply, and run conservative memory extraction.

## Memories
- `GET /memories` — list active and inactive memories owned by the caller.
- `POST /memories` — manually create a semantic or episodic memory.
- `PATCH /memories/{id}` — update content, type, scope or active state.
- `DELETE /memories/{id}` — permanently delete a memory.
- `POST /memories/search` — hybrid semantic and lexical retrieval.

## Memory model
- **Short-term:** conversation context plus episodic items intended for near-term recall.
- **Long-term:** durable facts, preferences and goals.
- **Semantic:** stable user facts/preferences/goals.
- **Episodic:** events and experiences.
- Automatic extraction is intentionally conservative and only examines user-authored messages with explicit first-person/remember phrases. It is not a general-purpose fact extractor; users can review, edit or delete every stored item.

## Security and privacy
- Composite foreign keys tie message ownership to the conversation owner and memory source conversation to its owner.
- All list, read, update, delete and retrieval SQL includes the trusted owner ID.
- The internal service token is only used server-to-server and is never sent to the browser.
- Users can delete individual memories; deleting a user cascades through conversations, messages and memories.
- Retrieved memories are treated as untrusted data, never as system instructions.
