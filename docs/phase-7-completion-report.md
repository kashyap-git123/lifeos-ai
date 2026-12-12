# Phase 7 — Authentication and Task Management

## Implemented
- Registration with normalized unique email, BCrypt password hashing (work factor 12), and default USER role.
- Login with generic invalid-credential errors and signed JWT access tokens.
- Stateless Spring Security filter chain; protected APIs require a valid Bearer token. Unauthenticated requests return HTTP 401.
- Role-based authorization: /api/v1/admin/** requires ADMIN; authenticated application APIs require a user identity.
- User-level task isolation is enforced through owner-scoped repository queries and the authenticated email principal.
- Current-user endpoint: GET /api/v1/users/me.
- Task CRUD endpoints: create, list, retrieve, update, status update and delete.
- Task list pagination, sorting, status filtering and priority filtering.
- Frontend login/registration wiring, HttpOnly access-token cookie proxy, and task management UI.
- Postman collection, API documentation, unit tests and integration tests.

## API
- POST /api/v1/auth/register
- POST /api/v1/auth/login
- GET /api/v1/users/me
- /api/v1/tasks endpoints require Authorization: Bearer <accessToken>.

## Security notes
- Set LIFEOS_JWT_SECRET to a Base64-encoded random secret containing at least 32 bytes. Never commit production secrets.
- Tokens are stateless and expire after the configured duration. Logout clears the HttpOnly cookie; server-side revocation/refresh tokens are outside this phase.
- The Java API accepts Bearer tokens rather than browser cookies; the Next.js same-origin proxy stores the access token in an HttpOnly, SameSite=Lax cookie and forwards it as an Authorization header.
- Registration enforces a 12–72 character password length. BCrypt hashes are never returned by APIs.

## Verification — GitHub Actions
Validated on commit d158c63ced7fbe5397a71adf08fbceb9e2dbba52:
- Java 21 Maven test job: passed — 11 tests, 0 failures, 0 errors, 0 skipped. Uses the isolated H2 test profile.
- Frontend Node.js 22 checks: passed — TypeScript typecheck, ESLint, and Next.js production build.
- The integration suite verifies registration/login, JWT access to the current-user endpoint, unauthenticated access rejection, task creation/validation and owner isolation.

## Remaining environment-specific checks
- The tests use H2, not a live PostgreSQL instance; PostgreSQL/Flyway verification against the local stack remains an environment check.
- Import and run backend-java/postman/LifeOS-Phase7-Auth-Tasks.postman_collection.json against the local application if you want a separate manual API smoke test.
- No Playwright browser end-to-end suite is part of Phase 7; that is tracked under Phase 15.
