# Frontend and database integration — Phase 6

## Request path

\`\`\`mermaid
flowchart LR
    Browser[Browser] --> Next[Next.js App Router]
    Next -->|same-origin /api/v1/* proxy| Java[Spring Boot]
    Next -->|server-side health probe| Actuator[Spring Boot Actuator]
    Java --> DB[(PostgreSQL 17 + pgvector)]
    Java -->|internal REST in later AI flows| Python[FastAPI AI service]
\`\`\`

The browser communicates only with Next.js. The Next.js route handler proxies application API calls to Spring Boot. The Python AI service remains private and is called by Java only.

## Frontend routes

| Route | Purpose |
|---|---|
| \`/dashboard\` | Workspace overview and Java backend status |
| \`/tasks\` | Task list integration screen |
| \`/planner\` | Natural-language task interpretation screen |
| \`/login\` | Login form |
| \`/register\` | Registration form |

## Proxy contract

- \`GET /api/health/backend\` calls Spring Boot \`GET /actuator/health\` server-side.
- \`GET|POST|PUT|PATCH|DELETE /api/v1/{path}\` forwards to Spring Boot \`/api/v1/{path}\`.
- \`LIFEOS_BACKEND_URL\` is server-only and must not use a \`NEXT_PUBLIC_\` prefix.
- Successful login responses with \`data.accessToken\` are converted into an HttpOnly, SameSite=Lax cookie. The cookie is Secure in production and the bearer token is removed from browser-readable JSON.
- Subsequent requests use the HttpOnly cookie as a Bearer token. Logout clears the cookie.
- Proxy path segments are validated and only allowlisted request headers are forwarded.
- The frontend never calls the Python service directly.

## API readiness

The frontend is wired to the Java API contracts. The existing Java service exposes task APIs and Actuator health; registration/login are Phase 7 work, and the public Java AI interpretation orchestration is Phase 8 work. The UI displays unavailable/401/404 responses rather than pretending endpoints exist.

## Database

PostgreSQL 17 with pgvector is provided by \`database/docker-compose.yml\`. The existing Phase 4 V1 migration creates the relational core. Phase 6 V2 enables pgvector and adds a composite task index. Embedding tables and vector indexes for RAG are deferred until the RAG phase.
