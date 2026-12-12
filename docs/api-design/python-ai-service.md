# Python AI Service API Contract

The FastAPI service is internal-only. Spring Boot is the trusted caller and the authority for authentication, authorization and persistence. The browser must call Spring Boot, not this service.

## Health
- `GET /health/live`: process liveness; no secret required.
- `GET /health/ready`: returns 200 only when `LIFEOS_INTERNAL_API_TOKEN` is configured, otherwise 503.

## Task interpretation
`POST /internal/v1/tasks/interpret`

Required header: `X-Internal-Service-Token: <shared-secret>`.

Request JSON:
```json
{"userContext":{"userId":101},"text":"Finish the API assignment by 2027-01-15 and make it high priority"}
```

Response JSON:
```json
{"suggestions":[{"title":"Finish the API assignment","description":null,"priority":"HIGH","dueAt":"2027-01-15T23:59:00Z","confidence":0.78}],"requiresConfirmation":true}
```

Python proposes suggestions only. It never writes tasks. Spring Boot must derive `userContext.userId` from the authenticated principal rather than accepting arbitrary frontend input. All suggestions require explicit user confirmation. The current Phase 5 interpreter is deterministic and conservative; LLM-backed planning is Phase 8.
