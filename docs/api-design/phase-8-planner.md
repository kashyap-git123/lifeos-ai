# Phase 8 API — Intelligent Planner
Authenticated public API:
- POST /api/v1/planner/plan accepts text, planningDate, availableMinutes, timezone and optional existing tasks. The Java service derives userContext from the authenticated account and calls Python internally.
Internal endpoints require X-Internal-Service-Token matching LIFEOS_INTERNAL_API_TOKEN:
- GET /internal/v1/planner/model reports configured provider/model/context.
- POST /internal/v1/planner/plan returns proposed task blocks, priorities, rationale, warnings and requiresConfirmation=true.
- POST /internal/v1/planner/evaluate calculates deterministic output-contract metrics for saved planner outputs.
Planner outputs are suggestions only. The API does not create, edit or complete user tasks.
