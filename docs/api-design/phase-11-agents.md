# Phase 11 — AI Agents and Research Assistant

## Scope and design
LifeOS AI adds a LangGraph supervisor/worker workflow to the Python AI service. A supervisor chooses from a strict allow-list of function tools; worker execution is split into task proposal, private knowledge retrieval, and cited research synthesis. The workflow graph has explicit supervisor, worker, human-approval, and finalization nodes.

## API
All endpoints are internal to Java and require `X-Internal-Service-Token`:
- `POST /internal/v1/agents/runs`: create a workflow run.
- `GET /internal/v1/agents/runs?user_id=...`: list the authenticated user's runs.
- `GET /internal/v1/agents/runs/{runId}?user_id=...`: inspect one run.
- `POST /internal/v1/agents/runs/{runId}/approval`: resume a checkpoint after an explicit human decision.
- `GET /internal/v1/agents/tools`: list safe tools.

The Java facade is `/api/v1/agents`; it derives user identity from the authenticated Principal and overwrites any caller-supplied user context.

## Safety and execution semantics
- Task agent output is a proposal only. No task is written by the Python agent. Approved proposals must be submitted via the normal authenticated Java task API.
- Knowledge and research tools reuse user-scoped document retrieval.
- The tool registry is allow-listed; tool names and argument types are checked before dispatch.
- Human approval pauses the LangGraph run through an interrupt. A later approval request resumes the same thread.
- LangGraph checkpoints are stored in a local SQLite file configured by `LIFEOS_AGENT_CHECKPOINT_PATH`; execution history and results are stored in PostgreSQL `agent_runs`, keyed by user.
- MCP is prepared as a documented integration boundary; no external MCP server or arbitrary remote tools are enabled by default.

## Configuration
- `LIFEOS_AGENT_CHECKPOINT_PATH` defaults to `./data/agent-checkpoints.sqlite3`.
- `LIFEOS_DATABASE_URL`, `LIFEOS_INTERNAL_API_TOKEN`, and the local Ollama settings are required as for the other internal AI endpoints.
- Install dependencies from `pyproject.toml` or `requirements.txt`.

## Limitations
Research currently searches the user's uploaded knowledge base; it does not browse the public internet. Model-generated tool choices and proposals are untrusted and must be reviewed. SQLite checkpoint durability depends on the configured local volume being persistent and backed up.
