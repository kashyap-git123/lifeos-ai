# Phase 11 — AI Agents and Research Assistant

## Roadmap scope

This phase implements the 11 items in the original project roadmap:
1. LangGraph state and nodes.
2. First agent workflow.
3. Tool/function calling.
4. Task agent.
5. Knowledge agent.
6. Research agent.
7. Supervisor-worker workflow.
8. Human approval.
9. Checkpoints and retries.
10. Agent execution history.
11. MCP integration exploration.

## Implementation delivered

- LangGraph `StateGraph` with typed shared state, supervisor, dispatch node, task/knowledge/research workers, approval interrupt, action execution and finalization.
- Local Ollama chat endpoint tool/function calling with bounded tool rounds and a strict tool registry.
- Task worker can inspect user-owned tasks and prepare task proposals; no new task is created before approval.
- Knowledge worker uses the existing owner-filtered RAG pipeline and citations.
- Research worker can search private knowledge and configured MCP read-only tools, then synthesize a source-aware brief.
- Supervisor selects specialist workers and their order. Workers execute sequentially so each step is visible and recoverable.
- Human approval uses LangGraph `interrupt()` and resumes through `Command(resume=...)`.
- Async PostgreSQL checkpointer persists graph state and approval waits across process restarts.
- Bounded retries are attached to supervisor, LLM/retrieval workers, action execution and finalization.
- Flyway V5 adds owner-scoped `agent_runs`, `agent_run_events` and `agent_actions` with action idempotency.
- Java authenticated gateway derives user ID from JWT principal; Python internal endpoints require the shared service token.
- Next.js AI agents workspace supports run submission, worker selection, run history, event traces and approval/rejection.
- Optional MCP Streamable HTTP adapter discovers and calls only explicitly allowlisted read-only tools.
- Postman collection, API docs, CI workflow, unit tests and PostgreSQL integration tests are included.

## Security and safety

- User ID is derived by Java, not trusted from browser input.
- Every agent run, task query, event and action is scoped to the authenticated owner.
- Tool dispatch uses a fixed allowlist. Unknown tool names are rejected.
- The task tool only proposes; task creation occurs after explicit approval.
- MCP write tools are not exposed to the model. MCP tools must be allowlisted in both `allowed_tools` and `read_only_tools`.
- Prompt and retrieved data are treated as untrusted content.
- Approved task actions use unique run/action keys to prevent duplicate task creation on retries.
- Checkpoint deserialization runs with strict msgpack mode.

## Local setup

1. Pull the merged `main` branch.
2. Install updated Python dependencies from `ai-engine-python` using `pip install -r requirements.txt` or rerun the existing setup script.
3. Ensure PostgreSQL is running. Flyway applies `V5__ai_agent_runs.sql` when Spring Boot starts.
4. Keep the same `LIFEOS_INTERNAL_API_TOKEN` configured in Java and Python.
5. Ensure Ollama is running and the configured chat model is available.
6. Optional: configure `LIFEOS_MCP_SERVERS_JSON` with trusted Streamable HTTP MCP servers. Only read-only tools in both allowlists are used.
7. Start Python, Java and Next.js, sign in and open **AI agents**.
8. Run a workflow such as: "Review my open tasks and project notes, and propose any missing action items."
9. Inspect the worker trace. If the task agent proposes tasks, approve or reject them; verify the tasks and run history afterwards.

## Validation

The Phase 11 GitHub Actions workflow runs:
- Python unit/API tests, including LangGraph approval/resume, tool dispatch, knowledge/research workers and retry behaviour.
- PostgreSQL 17/pgvector integration for run ownership, event history and action idempotency after applying V1–V5.
- Java 21 Spring integration tests for authenticated gateway and server-derived ownership.
- Frontend TypeScript typecheck, ESLint and Next.js production build.

Final validation passed on commit `3c726af2023ac95635048ecf93e97d5c3dc8bd72` (workflow run [48981755430](https://github.com/kashyap-git123/lifeos-ai/actions/runs/48981755430)): Python **74 passed**, including live PostgreSQL 17/pgvector agent ownership, action idempotency and a durable LangGraph checkpoint/approval/resume test across two separate PostgreSQL connections; Java 21 **26 tests passed, 0 failures**; frontend TypeScript typecheck, ESLint and Next.js production build all passed. Phase 7, Phase 9 and Phase 10 regression workflows also passed on this commit.

## Limitations

- Workers are sequential, not parallel fan-out.
- MCP currently supports Streamable HTTP only. No stdio process launch or OAuth flow is configured.
- MCP tools are read-only. External write-capable MCP tools are deliberately not executed.
- Research quality depends on the local model, private knowledge corpus and any configured MCP server; source outputs must be reviewed.
- The default research path does not silently browse the public internet. Configure a trusted MCP research/search service if public web research is required.
- Tool calls are bounded to three model/tool rounds per worker.
- Human approval currently covers task creation proposals. Additional write tools require their own approval and idempotency implementation.
