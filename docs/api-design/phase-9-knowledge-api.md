# Phase 9 Knowledge API

All public endpoints require the user's LifeOS JWT. The Java controller resolves the authenticated user's database ID and never accepts an owner ID from the browser.

## Upload a document
`POST /api/v1/knowledge/documents`

Content type: `multipart/form-data`, field: `file`.

Accepted extensions: PDF, DOCX, TXT. Maximum size: 10 MiB. The service hashes the uploaded bytes and returns the existing document if the same user uploads identical content again.

## List documents
`GET /api/v1/knowledge/documents`

Returns the authenticated user's documents and indexed chunk counts.

## Delete a document
`DELETE /api/v1/knowledge/documents/{documentId}`

Deletes only a document owned by the authenticated user. PostgreSQL cascades deletion to its chunks.

## Ask a question
`POST /api/v1/knowledge/query`

Request:
```json
{
  "query": "What does the architecture brief say about vector search?",
  "topK": 6,
  "multiHop": false
}
```

Response data includes `answer`, selected `citations` (document ID, filename, page, quote, chunk index), retrieval metadata, warnings and `requires_review`.

Set `multiHop` to true to run the experimental two-pass retrieval workflow.

## Internal FastAPI routes

All internal routes require `X-Internal-Service-Token`. They are intended for Spring Boot only. The `user_id` parameter is always derived by Java from the authenticated principal.
