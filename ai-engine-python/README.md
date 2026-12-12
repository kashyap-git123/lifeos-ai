# LifeOS AI — Python AI Service

Internal FastAPI service for AI capabilities. Spring Boot calls this service; the browser/frontend must not call it directly.

## Phase 5 foundation
- Reproducible virtual-environment scripts for Windows and macOS/Linux.
- Modular FastAPI service with Pydantic v2 schemas, liveness/readiness endpoints and shared-secret protected internal APIs.
- Deterministic task-interpretation baseline and Java-to-Python contract tests.

## Phase 8 — Ollama intelligent planner
- Local Ollama model gateway using `/api/chat` with JSON mode.
- Default model: `qwen2.5:3b`; configurable base URL, model, timeout and context window.
- Prompt templates treat user-provided text as untrusted data and require explicit human confirmation.
- Structured task extraction, priority suggestions, time estimates and daily schedule proposals.
- Timezone-aware schedule checks and deterministic fallback for malformed model output. Ollama connection failures return HTTP 503 rather than pretending the model ran.
- Planner evaluation endpoint reports deterministic contract metrics; it does not claim semantic quality.

## Install Ollama and the model

Windows PowerShell:
```powershell
cd ai-engine-python
.\scripts\setup.ps1
.\.venv\Scripts\Activate.ps1
.\scripts\install-ollama.ps1

```

macOS/Linux:
```bash
cd ai-engine-python
bash scripts/setup.sh
source .venv/bin/activate
bash scripts/install-ollama.sh

```

The setup script creates `.env` from `.env.example` automatically. Open that file and set `LIFEOS_INTERNAL_API_TOKEN` to a random secret of at least 32 bytes. Use the same value in the Java environment. Never commit a real token or the local `.env` file.

The install scripts install Ollama if it is absent, pull the configured model, and send a real JSON-mode chat request to verify inference. The default model can be changed with `LIFEOS_OLLAMA_MODEL`.

## Run the services

Start Ollama, then run FastAPI:
```bash
# macOS/Linux
bash scripts/run.sh
```
Windows:
```powershell
.\scripts\run.ps1
```

Configure Java with `LIFEOS_AI_BASE_URL=http://127.0.0.1:8000` and the same `LIFEOS_INTERNAL_API_TOKEN`. Start Spring Boot and the Next.js frontend, sign in, and open **AI planner**.

## API
- `GET /health/live`: process liveness.
- `GET /health/ready`: ready only when internal service authentication is configured.
- `GET /internal/v1/planner/model`: configured Ollama provider/model/context (internal token required).
- `POST /internal/v1/planner/plan`: structured plan proposal (internal token required).
- `POST /internal/v1/planner/evaluate`: deterministic contract metrics (internal token required).
- `POST /internal/v1/tasks/interpret`: deterministic Phase 5 compatibility endpoint.

Public browser requests go to authenticated Java `POST /api/v1/planner/plan`. Java derives the user ID from the authenticated principal and forwards the request with the internal service token. Python never authenticates users or persists tasks. Planner output is always a proposal; the user must approve it before creating or changing tasks.

## Tokenization and context windows
The gateway estimates input tokens using a conservative character-count heuristic (roughly four characters per token) and rejects prompts over the configured `LIFEOS_OLLAMA_NUM_CTX`. This is a preflight estimate, not the exact tokenizer count for Qwen. Ollama receives the configured value as `num_ctx`.

## Tests
```bash
bash scripts/test.sh
```
The Phase 8 Postman collection is `postman/LifeOS-Phase8-Planner.postman_collection.json`. Automated CI also installs Ollama, pulls the configured model and runs a JSON-mode inference smoke test.

## Evaluation caveat
The evaluation endpoint measures response-contract validity, confirmation behaviour and urgent-priority frequency. These deterministic checks are useful for regressions but are not a semantic-quality benchmark. Human-labelled examples and review are required before making accuracy claims.
