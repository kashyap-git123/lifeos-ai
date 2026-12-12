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


## Phase 9 — Personal Knowledge Brain and Advanced RAG

The Python service now supports a private document knowledge base:
- PDF, DOCX and UTF-8 TXT uploads (10 MB maximum); text extraction, Unicode cleanup and overlapping 1,200-character chunks.
- Local 768-dimensional embeddings using Ollama `nomic-embed-text`.
- PostgreSQL/pgvector storage, cosine semantic search and user-scoped document/chunk access.
- BM25Okapi keyword search, reciprocal-rank fusion and deterministic term-overlap reranking.
- Citation-grounded answer generation using the local `qwen2.5:3b` model.
- Experimental two-pass multi-hop retrieval and labelled Recall@K/citation/support evaluation.

### Phase 9 local configuration

The `.env.example` includes:
- `LIFEOS_DATABASE_URL`: PostgreSQL connection string for the same database used by Java.
- `LIFEOS_EMBEDDING_MODEL=nomic-embed-text`.
- `LIFEOS_EMBEDDING_DIMENSIONS=768`.
- `LIFEOS_INTERNAL_API_TOKEN`: same random secret as the Java backend.

Start the pgvector database:
```bash
docker compose -f database/docker-compose.yml up -d
```
Start Spring Boot once so Flyway applies `V3__create_knowledge_base.sql`. Then run the Ollama installer again; it now pulls both `qwen2.5:3b` and `nomic-embed-text`, and checks both chat inference and a 768-dimensional embedding.

### Knowledge API

Public, authenticated Java endpoints:
- `POST /api/v1/knowledge/documents` — multipart field `file`.
- `GET /api/v1/knowledge/documents`.
- `DELETE /api/v1/knowledge/documents/{documentId}`.
- `POST /api/v1/knowledge/query` — `{ "query": "...", "topK": 6, "multiHop": false }`.

The frontend **Knowledge brain** page supports upload, document listing/deletion, hybrid search, citations and the experimental multi-hop toggle. The browser calls Java only; Java derives the owner ID from the JWT principal before forwarding to FastAPI.

Internal endpoints are documented in `docs/api-design/phase-9-knowledge-api.md`. Import `postman/LifeOS-Phase9-Knowledge.postman_collection.json` for direct internal API testing.

### RAG evaluation and limitations

The labelled evaluation endpoint reports Recall@K, citation rate and human-labelled support rate. It does not autonomously prove factual correctness. The reranker is a lightweight term-overlap baseline rather than a trained cross-encoder. BM25 scans up to 10,000 chunks per user. Text-based PDFs are supported; OCR for scanned PDFs is not included. Multi-hop is experimental. Verify important claims against the returned excerpts.

Run the Python test suite with `python -m pytest -q` from `ai-engine-python`. GitHub Actions also runs the live PostgreSQL/pgvector integration test, Java tests, frontend checks and a real Ollama embedding-model smoke test.


## Phase 11 — AI Agents and Research Assistant

The service now includes a LangGraph supervisor/worker workflow:
- Supervisor routes goals to task, knowledge and research specialists.
- Task agent uses Ollama tool/function calling to inspect the caller's tasks and propose new tasks.
- Knowledge agent uses the existing private RAG pipeline.
- Research agent searches private knowledge and configured MCP read-only tools.
- A LangGraph human-approval interrupt pauses before task proposals execute. Approved runs resume from the saved PostgreSQL checkpoint; rejected proposals are not executed.
- Agent runs, events and idempotent action records are stored in PostgreSQL.
- Worker and action nodes use bounded retries.

### Install dependencies

Run the normal project setup again or install directly:
```bash
python -m pip install -r requirements.txt
```

### MCP configuration

MCP is optional. Configure `LIFEOS_MCP_SERVERS_JSON` in `.env` with trusted Streamable HTTP servers. Each tool must be present in both `allowed_tools` and `read_only_tools` to be exposed to the research agent.

```json
[
  {
    "name": "internal-docs",
    "url": "http://127.0.0.1:9000/mcp",
    "allowed_tools": ["search_docs"],
    "read_only_tools": ["search_docs"]
  }
]
```

Only read-only MCP tools are currently invoked. No MCP server is required for local task, knowledge or research agents.

### Agent APIs

Authenticated Java gateway:
- `POST /api/v1/agents/runs` — start a supervisor workflow.
- `GET /api/v1/agents/runs` — list your execution history.
- `GET /api/v1/agents/runs/{runId}` — retrieve run details and events.
- `POST /api/v1/agents/runs/{runId}/approval` — approve or reject proposed task actions.
- `GET /api/v1/agents/mcp/tools` — list configured read-only MCP tools.

The browser communicates with Java only. Java derives the user ID from the authenticated principal. Python internal routes require the service token. See `docs/api-design/phase-11-agents-api.md` and import `postman/LifeOS-Phase11-Agents.postman_collection.json`.

Open **AI agents** in the Next.js workspace to submit a goal, select workers, inspect execution history and review approval requests.


## Phase 12 — Traditional machine learning

The internal service now includes a reproducible synthetic productivity dataset and a complete classical ML baseline:
- Pandas cleaning, imputation and engineered productivity features.
- Random forest classification for completion likelihood.
- Random forest regression for actual completion duration.
- StandardScaler and exploratory four-cluster KMeans.
- Held-out accuracy, F1, ROC-AUC, MAE, RMSE, R² and silhouette metrics.
- Local SHAP TreeExplainer feature impacts.
- Protected FastAPI endpoints for dataset summary, metrics, predictions, explanations and cluster profiles.

The authenticated Next.js **Productivity insights** workspace calls Spring Boot only. Java forwards requests to the internal FastAPI service using the shared service token. Install the expanded Python dependencies with `python -m pip install -r requirements-dev.txt` or `python -m pip install -e ".[dev]"`.

All training data is synthetic. It is not your personal task history and the metrics are not real-world accuracy claims. See `docs/api-design/phase-12-traditional-ml.md` and `docs/phase-12-completion-report.md`.


### Phase 12 verification

Import `postman/LifeOS-Phase12-Traditional-ML.postman_collection.json` and set `baseUrl` and `accessToken` to test the authenticated dataset, metrics, prediction, SHAP explanation and cluster APIs. The collection also checks that unauthenticated access is rejected.

Automated Phase 12 CI passed with 86 Python tests (including PostgreSQL/pgvector integration), Ruff, 30 Java tests and frontend typecheck/lint/production build. See `../docs/phase-12-completion-report.md` for the complete scope and limitations.


## Phase 13 — Fine-tuning and Multimodal AI

The internal FastAPI service now includes:
- Transformer/causal-attention fundamentals and a reproducible PEFT LoRA training experiment against a small pretrained causal model.
- A synthetic LifeOS instruction dataset with separate training and validation JSONL files.
- Baseline-versus-LoRA held-out loss and perplexity evaluation.
- Speech-to-text through faster-whisper, image OCR through Tesseract, and visual question answering through BLIP.
- Meeting audio transcription plus extractive summary, decision candidates and action-item candidates. These remain suggestions requiring human review.

### Optional dependencies and model setup

Install the multimodal extra from this directory:

    pip install -e '.[multimodal]'

Install the Tesseract system executable and required language packs separately. The first use of faster-whisper and BLIP may download model weights; cache the models before running in an offline environment. The LoRA training default is Qwen2.5-0.5B-Instruct and can be replaced with a local model path.

### Internal API

All endpoints require the existing X-Internal-Service-Token and are under /internal/v1/multimodal:
- GET /capabilities
- POST /speech-to-text (multipart audio file)
- POST /ocr (multipart image file; optional language)
- POST /image-understanding (multipart image and question)
- POST /meeting-summary (transcript JSON)
- POST /meeting-from-audio (multipart audio file)

The browser must call authenticated Spring Boot endpoints only. Keep the Python service private, enforce ownership and consent in Java, apply malware scanning and retention controls, and do not log raw media by default.

### LoRA experiment

See src/lifeos_ai/services/multimodal/finetuning/README.md and docs/phase-13-fine-tuning-multimodal-ai.md. Run the training and evaluation scripts from this directory. The bundled dataset is synthetic and tiny; metrics are engineering evidence only, not production model-quality claims. Audio/vision inference requires the optional dependencies and local model weights.
