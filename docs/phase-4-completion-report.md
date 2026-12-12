# Phase 4 — Java Spring Boot Backend

Implemented on branch `phase-4-5-implementation-check`.

## Included
- Modular common, user, role, and task packages; JPA entities and Spring Data repositories.
- Task CRUD APIs with owner-level data isolation, pagination, status/priority filters, and allow-listed sorting.
- Request validation, global exception handling, and API response envelopes.
- PostgreSQL Flyway migration and H2 test profile.
- JUnit/Mockito service tests, MockMvc integration tests, and Postman smoke-test collection.

## Endpoints
- `POST /api/v1/tasks`
- `GET /api/v1/tasks` (page, size, status, priority, sortBy, direction)
- `GET /api/v1/tasks/{taskId}`
- `PUT /api/v1/tasks/{taskId}`
- `PATCH /api/v1/tasks/{taskId}/status`
- `DELETE /api/v1/tasks/{taskId}`

Task ownership is resolved from the authenticated `Principal`, never from a client-supplied owner ID. Runtime Maven tests and Postman execution have not been run here. Run `./mvnw test` from `backend-java/` with Java 21 and Maven Wrapper distribution access, then exercise the collection against PostgreSQL.
