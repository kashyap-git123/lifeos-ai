# LifeOS AI — Python AI Service

Internal FastAPI service for AI capabilities. Spring Boot calls this service; the browser/frontend must not call it directly.

## Phase 5 scope
- Reproducible virtual-environment scripts for Windows and macOS/Linux.
- Modular FastAPI service with Pydantic v2 schemas.
- Liveness and readiness endpoints.
- Internal task interpretation endpoint with shared-secret authentication.
- Pytest unit, API and Java-contract tests.
- Java 21 HTTP smoke client for a live Java-to-FastAPI request.

The interpreter is a deterministic rule-based baseline, not an LLM. Ollama, model gateway and richer extraction belong to Phase 8. Only explicit ISO dates are interpreted; relative dates are not guessed. Suggestions always require user confirmation and are never persisted by Python.

## Setup — Windows PowerShell
```powershell
cd ai-engine-python
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
# Set LIFEOS_INTERNAL_API_TOKEN in .env to a random secret of at least 32 bytes.
.\scripts\run.ps1
```
In another terminal, activate the environment and run `.\scripts\test.ps1`.

## Setup — macOS/Linux
```bash
cd ai-engine-python
bash scripts/setup.sh
source .venv/bin/activate
cp .env.example .env
# Set LIFEOS_INTERNAL_API_TOKEN in .env to a random secret of at least 32 bytes.
bash scripts/run.sh
```
In another terminal run `bash scripts/test.sh`.

## API
- `GET /health/live`: process liveness.
- `GET /health/ready`: ready only when internal service authentication is configured.
- `POST /internal/v1/tasks/interpret`: requires `X-Internal-Service-Token` and JSON `{ "userContext": { "userId": 101 }, "text": "Finish the API assignment by 2027-01-15 and make it high priority" }`.

Response shape: `{ "suggestions": [{ "title": "Finish the API assignment", "description": null, "priority": "HIGH", "dueAt": "2027-01-15T23:59:00Z", "confidence": 0.78 }], "requiresConfirmation": true }`.

Java remains authoritative for user authentication, authorization and task persistence. Java must construct `userContext` from its authenticated principal; never trust a frontend-supplied user ID. Never commit `.env` or real service tokens.

## Java-to-Python smoke test
Start FastAPI, export the same `LIFEOS_INTERNAL_API_TOKEN` in the Java terminal, then run `bash scripts/test-java-integration.sh` (or the PowerShell equivalent). The test sends a real HTTP request from Java 21.
