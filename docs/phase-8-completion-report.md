# Phase 8 — LLM Engineering and Intelligent Planner

## Implemented
- Local Ollama provider gateway using Ollama /api/chat with JSON response mode.
- Configurable local model, base URL, request timeout and context window.
- Versioned planner prompt with untrusted-input handling and explicit user confirmation.
- Validated task inputs and structured schedule outputs with priorities, deadlines, estimates and rationale.
- Natural-language input is sent through the Java API to the Python planner and configured local model.
- Deterministic local fallback schedules supplied tasks by deadline and priority when model output is malformed. It does not pretend to extract tasks when Ollama is unavailable.
- Timezone validation and schedule capacity checks.
- Planner evaluation endpoint reports schema-valid rate, confirmation rate and urgent-rate. These are contract metrics, not semantic-quality scores.
- Frontend planner now calls the authenticated Java API; Java forwards only server-derived user identity and trusted internal service credentials.
- Postman collection, configuration example and unit/API tests.

## Local model setup (manual workstation step)
1. Install Ollama from https://ollama.com.
2. Run: ollama pull qwen2.5:3b (or configure another compatible model).
3. Confirm ollama list shows the model.
4. Configure LIFEOS_OLLAMA_BASE_URL, LIFEOS_OLLAMA_MODEL and matching LIFEOS_INTERNAL_API_TOKEN values.
5. Start the Python service, Java backend and frontend; run the Phase 8 Postman collection.

## API
- Authenticated public API: POST /api/v1/planner/plan
- Internal API: GET /internal/v1/planner/model
- Internal API: POST /internal/v1/planner/plan
- Internal API: POST /internal/v1/planner/evaluate
Internal endpoints require X-Internal-Service-Token matching LIFEOS_INTERNAL_API_TOKEN.

## Tokenization and context windows
The gateway uses a conservative character-based estimate (approximately four UTF-8 characters per token) to preflight the configured context budget. This is an estimate, not model tokenizer output. The context window is passed to Ollama as num_ctx. Model-specific tokenization can differ.

## Evaluation
The evaluation endpoint provides repeatable contract metrics. A labelled golden set and semantic human review remain necessary before making quality claims.
