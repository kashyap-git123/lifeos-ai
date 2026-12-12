# Phase 8 — LLM Engineering and Intelligent Planner

## Implemented
- Ollama model gateway using the local `/api/chat` endpoint with JSON response mode.
- Configurable local model, base URL, request timeout and context window. Default: `qwen2.5:3b`.
- Repeatable Windows PowerShell and macOS/Linux install scripts. They install Ollama if needed, pull the configured model and verify a real JSON-mode inference request.
- Versioned planner prompt (`daily-planner-v1`) with untrusted-input boundaries, explicit response contract and mandatory user confirmation.
- Validated Pydantic contracts for natural-language planning, task extraction, priorities, estimates and schedule blocks.
- Timezone-aware daily schedule proposals with work-window, task-duration, overlap, ordering and available-capacity checks.
- Deterministic fallback for malformed or invalid model output. It schedules only supplied tasks and never fabricates extracted tasks. Ollama connection failure returns HTTP 503.
- Authenticated Java endpoint derives the user identity from the security principal and calls Python with the internal service token.
- Frontend AI Planner sends requests through Java and displays proposal blocks, model metadata and warnings.
- Planner evaluation endpoint provides deterministic schema-contract, confirmation and urgent-priority metrics.
- Postman collection, configuration examples, API docs, unit/API/integration tests and CI workflow.

## Local Ollama setup
From `ai-engine-python`:

Windows PowerShell:
```powershell
.\scripts\install-ollama.ps1
```

macOS/Linux:
```bash
bash scripts/install-ollama.sh
```

The scripts install Ollama if it is missing, download `qwen2.5:3b`, and execute a JSON-mode inference smoke test. The CI workflow performed this same installation, model pull and inference successfully on an ephemeral GitHub-hosted runner. The local workstation script is ready, but it still needs to be run on the developer's own machine.

## API
- Authenticated public API: `POST /api/v1/planner/plan`
- Internal API: `GET /internal/v1/planner/model`
- Internal API: `POST /internal/v1/planner/plan`
- Internal API: `POST /internal/v1/planner/evaluate`

Internal endpoints require `X-Internal-Service-Token` matching `LIFEOS_INTERNAL_API_TOKEN`. Java derives user identity from the authenticated account; Python does not authenticate users or persist tasks. Planner output is a proposal only and does not create, edit or complete tasks.

## Tokenization and context windows
The gateway estimates input tokens with a conservative character-count heuristic (approximately four characters per token) and preflights against `LIFEOS_OLLAMA_NUM_CTX`. The configured context window is passed to Ollama as `num_ctx`. This is explicitly an estimate, not the exact Qwen tokenizer count.

## Verification — GitHub Actions
Successful run: [Phase 8 validation #48976892750](https://github.com/kashyap-git123/lifeos-ai/actions/runs/48977041187).

- Python AI service: **30 passed**.
- Java 21 backend: **12 passed, 0 failures, 0 errors**.
- Frontend: **TypeScript typecheck passed, ESLint passed, Next.js production build passed**.
- Ollama: **installation passed, `qwen2.5:3b` model pull passed, real JSON-mode inference passed**.

## Evaluation caveat
The evaluation endpoint measures deterministic output-contract validity, confirmation behaviour and urgent-priority frequency. These are regression/contract metrics, not semantic-quality scores. A human-labelled golden dataset and human review are still needed before making accuracy claims.
