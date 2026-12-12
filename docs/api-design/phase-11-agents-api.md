# Phase 11 — AI Agents API

All browser traffic goes through authenticated Spring Boot. Java derives the owner ID from the JWT principal and forwards the request to FastAPI with the internal service token. The browser never receives the internal token or supplies a trusted owner ID.

## Public Java gateway

- `POST /api/v1/agents/runs` — start a workflow. Body: `{"goal":"Review my open tasks and project notes","agents":["task","knowledge","research"]}`. The agents array is optional; the supervisor chooses when omitted.
- `GET /api/v1/agents/runs` — list the caller's recent runs.
- `GET /api/v1/agents/runs/{runId}` — retrieve a run and its event history.
- `POST /api/v1/agents/runs/{runId}/approval` — resume a paused workflow. Body: `{"approved":true,"reason":"Create these action items"}`.
- `GET /api/v1/agents/mcp/tools` — list configured, explicitly allowlisted read-only MCP tools.

## Internal Python API

Every endpoint requires `X-Internal-Service-Token`. Java appends the owner ID from the authenticated principal:
- `POST /internal/v1/agents/runs?user_id=...`
- `GET /internal/v1/agents/runs?user_id=...`
- `GET /internal/v1/agents/runs/{runId}?user_id=...`
- `POST /internal/v1/agents/runs/{runId}/approval?user_id=...`
- `GET /internal/v1/agents/mcp/tools`

## Supervisor and worker workflow

LangGraph StateGraph uses a shared typed state and nodes:
1. Supervisor selects and orders requested specialist workers.
2. Task worker can list the authenticated user's tasks and propose task creation through Ollama tool/function calling.
3. Knowledge worker calls the existing private hybrid RAG service.
4. Research worker can search private knowledge and configured MCP read-only tools, then produce a source-aware summary.
5. Human approval node pauses the graph with `interrupt()` if task proposals exist.
6. Approved actions resume from the Postgres checkpoint and execute exactly once using the run/action idempotency key. Rejected actions are not executed.
7. Final node stores a structured result and summary.

Workers run sequentially in supervisor-selected order. Each LLM/retrieval worker has a bounded retry policy. A transient failure resumes at the failed graph node rather than redoing completed nodes.

## Checkpointing and execution history

- `langgraph-checkpoint-postgres` AsyncPostgresSaver stores durable graph state in PostgreSQL.
- The first agent execution calls `AsyncPostgresSaver.setup()` to create checkpoint tables.
- `agent_runs` stores the owner, goal, selected agents, status, final result and approval payload.
- `agent_run_events` stores supervisor, worker, approval, action and error events.
- `agent_actions` stores approved task actions with a unique `(run_id, action_key)` idempotency constraint.
- Run lookup, history and actions are always scoped by user ID. A user cannot inspect or resume another user's run.

## MCP integration

Configure `LIFEOS_MCP_SERVERS_JSON` in the Python environment. Example:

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

Only Streamable HTTP endpoints are currently supported. Tool names must appear in both allowlists to be discovered and callable. The research agent only receives read-only tools. No shell, arbitrary Python, filesystem, or unapproved tool execution is exposed. MCP servers are optional; all local agents work without one.

## Safety boundaries

- Task creation is a proposal until the human approval node is resumed with `approved=true`.
- Unknown tool names are denied.
- MCP tools must be explicitly allowlisted as read-only.
- Tool arguments are validated and bounded; task deadlines must include a timezone.
- Retrieved document text and MCP outputs are untrusted data, never system instructions.
- Agent run and action data are owner-scoped.
- LangGraph checkpoint deserialization uses strict msgpack mode.
