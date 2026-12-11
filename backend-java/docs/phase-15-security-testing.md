# Phase 15 — Application testing and security

## Implemented controls
- Java API throttling: 120 requests/minute per authenticated principal (or remote IP for anonymous clients); 10 requests/minute per remote IP for login/registration. Do not trust X-Forwarded-For from arbitrary clients.
- Durable metadata-only audit events: migration V6 stores request ID, one-way actor hash, method, route without query string, status and duration. It does not store request bodies, passwords, JWTs or raw email addresses.
- Baseline response headers: nosniff, frame denial, referrer policy, permissions policy and no-store.
- Document upload validation in Java and Python: safe basename, extension/MIME allowlist, 20 MB limit, file signatures, UTF-8 text, DOCX archive bounds and macro rejection.
- Prompt-injection boundaries: retrieved documents, transcripts and recalled memory are treated as untrusted data. Heuristic signals are advisory only.
- Agent tool calls use an explicit allowlist, strict per-tool argument schemas and bounded limits.
- Java unit tests plus a PostgreSQL Testcontainers audit-persistence test, Python security tests and Playwright authentication-page smoke tests.
- GitHub Actions CI and Dependabot dependency updates.

## Operational constraints
- Rate limiting is per-process and resets on restart. It is suitable only for a single application instance; use a shared Redis-backed limiter before horizontal scaling.
- Audit writes are best effort. Application requests remain available during audit-store outages; monitor the audit_persistence_failed log event.
- Prompt-injection heuristics are not a complete detector. The actual controls are instruction/data separation, strict tool schemas, least privilege, output validation and human approval.
- Playwright tests require a browser installation. Backend-dependent integration tests need the complete stack.

## Local verification
PowerShell:
`cd backend-java; mvn test`
`cd ..\\ai-engine-python; python -m pip install -e '.[dev]'; python -m pytest; ruff check src tests`
`cd ..\\frontend; npm install; npx playwright install chromium; npm run test:e2e; npm run lint; npm run typecheck; npm run build`

The GitHub Actions run passed 21 Java tests (including a pgvector PostgreSQL Testcontainers migration/audit test), Python pytest/Ruff, frontend lint/typecheck/build and Playwright smoke tests. Runtime verification on the target Windows workstation, live rate-limit behavior, cross-user authorization checks and vulnerability triage remain release gates.
