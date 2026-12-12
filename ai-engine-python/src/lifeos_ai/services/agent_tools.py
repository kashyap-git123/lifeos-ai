"""Strict tool schemas and owner-scoped tool dispatch for LifeOS agents."""
import json
import re
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from lifeos_ai.services.agent_store import AgentStore
from lifeos_ai.services.knowledge_store import connection

TASK_TOOLS = [
    {"type": "function", "function": {"name": "list_my_tasks",
     "description": "List the current user's tasks. This is read-only.",
     "parameters": {"type": "object", "properties": {
         "status": {"type": "string", "enum": ["TODO", "IN_PROGRESS", "COMPLETED", "CANCELLED"]},
         "limit": {"type": "integer", "minimum": 1, "maximum": 20}},
         "required": []}}},
    {"type": "function", "function": {"name": "propose_task",
     "description": "Propose a new task for the user. This does NOT create it; it queues a proposal for explicit human approval.",
     "parameters": {"type": "object", "properties": {
         "title": {"type": "string", "minLength": 3, "maxLength": 255},
         "description": {"type": "string", "maxLength": 10000},
         "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "URGENT"]},
         "due_at": {"type": "string", "description": "Optional ISO-8601 timestamp with timezone"}},
         "required": ["title"]}}},
]


def list_user_tasks(user_id: int, status: str | None = None, limit: int = 10) -> list[dict]:
    limit = max(1, min(int(limit), 20))
    allowed = {"TODO", "IN_PROGRESS", "COMPLETED", "CANCELLED"}
    if status not in allowed:
        status = None
    with connection() as conn:
        if status:
            rows = conn.execute(
                """SELECT id,title,description,status,priority,due_at
                   FROM tasks WHERE user_id=%s AND status=%s
                   ORDER BY due_at NULLS LAST,created_at DESC LIMIT %s""",
                (user_id, status, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """SELECT id,title,description,status,priority,due_at
                   FROM tasks WHERE user_id=%s
                   ORDER BY due_at NULLS LAST,created_at DESC LIMIT %s""",
                (user_id, limit),
            ).fetchall()
    return rows


class AgentToolDispatcher:
    def __init__(self, user_id: int, run_id: UUID, store: AgentStore,
                 knowledge_search=None, mcp_registry=None):
        self.user_id = user_id
        self.run_id = run_id
        self.store = store
        self.knowledge_search = knowledge_search
        self.mcp_registry = mcp_registry
        self.pending_actions: list[dict] = []

    async def __call__(self, name: str, arguments: dict[str, Any]) -> dict:
        if name == "list_my_tasks":
            return {"tasks": list_user_tasks(self.user_id, arguments.get("status"),
                                              arguments.get("limit", 10))}
        if name == "propose_task":
            title = str(arguments.get("title", "")).strip()
            if not 3 <= len(title) <= 255:
                return {"error": "Task title must contain 3–255 characters."}
            priority = str(arguments.get("priority", "MEDIUM")).upper()
            if priority not in {"LOW", "MEDIUM", "HIGH", "URGENT"}:
                priority = "MEDIUM"
            due_at = arguments.get("due_at")
            if due_at:
                try:
                    parsed = datetime.fromisoformat(str(due_at).replace("Z", "+00:00"))
                    if parsed.tzinfo is None:
                        return {"error": "due_at must include a timezone."}
                    due_at = parsed.astimezone(timezone.utc).isoformat()
                except ValueError:
                    return {"error": "due_at must be a valid ISO-8601 timestamp."}
            payload = {"title": title, "description": str(arguments.get("description") or "")[:10000],
                       "priority": priority, "due_at": due_at}
            key = f"task-{len(self.pending_actions) + 1}"
            self.pending_actions.append({"action_key": key, "action_type": "CREATE_TASK", "payload": payload})
            return {"proposal": payload, "status": "WAITING_FOR_HUMAN_APPROVAL",
                    "message": "No task has been created. The user must approve this proposal."}
        if name == "search_personal_knowledge":
            if self.knowledge_search is None:
                return {"error": "Personal knowledge search is unavailable."}
            query = str(arguments.get("query", "")).strip()
            if len(query) < 2:
                return {"error": "Search query is too short."}
            return await self.knowledge_search(query)
        if name.startswith("mcp__"):
            if self.mcp_registry is None:
                return {"error": "No MCP registry is configured."}
            parts = name.split("__", 2)
            if len(parts) != 3:
                return {"error": "Invalid MCP tool identifier."}
            return await self.mcp_registry.call_read_only(parts[1], parts[2], arguments)
        return {"error": "Tool is not registered or not permitted."}


def tool_schema(name: str, description: str, properties: dict, required: list[str] | None = None) -> dict:
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": properties, "required": required or []}}}
