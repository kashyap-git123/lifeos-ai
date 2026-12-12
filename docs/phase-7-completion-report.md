# Phase 7 — Authentication and Task Management

## Implemented
- Registration with normalized unique email, BCrypt password hashing (work factor 12), and default USER role.
- Login with generic invalid-credential errors and signed JWT access tokens.
- Stateless Spring Security filter chain; protected APIs require a valid Bearer token.
- Role-based authorization: /api/v1/admin/** requires ADMIN; authenticated application APIs require a user identity.
- User-level task isolation is retained through owner-scoped repository queries and authenticated email principal.
- Current-user endpoint: GET /api/v1/users/me.
- Frontend login/registration API wiring and task CRUD UI with status/priority filters and pagination.
- Postman collection and unit tests added.

## API
- POST /api/v1/auth/register
- POST /api/v1/auth/login
- GET /api/v1/users/me
- Existing /api/v1/tasks endpoints require Authorization: Bearer <accessToken>.

## Security notes
- Set LIFEOS_JWT_SECRET to a Base64-encoded random secret containing at least 32 bytes. Never commit production secrets.
- Tokens are stateless and expire after the configured duration. Logout is client-side token disposal; server-side revocation/refresh tokens are outside this phase.
- CSRF is disabled because this API uses Authorization Bearer tokens and does not rely on ambient browser cookies.
- Registration enforces a 12–72 character password length. BCrypt hashes are never returned by APIs.

## Verification
Tests are included but must be run in the target environment with Java 21 and PostgreSQL. Maven and browser tests were not executed during this implementation.
