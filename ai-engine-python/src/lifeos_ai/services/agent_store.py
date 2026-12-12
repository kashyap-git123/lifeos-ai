"""Durable agent runs, event history and idempotent approved task actions."""
import json
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from lifeos_ai.services.knowledge_store import connection


class AgentStore:
    def create_run(self, user_id: int, goal: str, requested_agents: list[str] | None) -> dict:
        run_id = uuid4()
        with connection() as conn:
            return conn.execute(
                """INSERT INTO agent_runs(id,user_id,thread_id,goal,requested_agents,status)
                   VALUES(%s,%s,%s,%s,%s::jsonb,'RUNNING')
                   RETURNING id,goal,requested_agents,status,result,pending_approval,error_message,
                             created_at,updated_at""",
                (run_id, user_id, run_id, goal, json.dumps(requested_agents or [])),
            ).fetchone()

    def get_run(self, user_id: int, run_id: UUID | str) -> dict | None:
        with connection() as conn:
            run = conn.execute(
                """SELECT id,goal,requested_agents,status,result,pending_approval,error_message,
                          created_at,updated_at
                   FROM agent_runs WHERE id=%s AND user_id=%s""",
                (run_id, user_id),
            ).fetchone()
            if run:
                run["events"] = conn.execute(
                    """SELECT id,event_type,node_name,message,payload,created_at
                       FROM agent_run_events WHERE run_id=%s AND user_id=%s
                       ORDER BY created_at,id""",
                    (run_id, user_id),
                ).fetchall()
            return run

    def list_runs(self, user_id: int, limit: int = 30) -> list[dict]:
        with connection() as conn:
            return conn.execute(
                """SELECT id,goal,requested_agents,status,result,pending_approval,error_message,
                          created_at,updated_at
                   FROM agent_runs WHERE user_id=%s ORDER BY created_at DESC,id DESC LIMIT %s""",
                (user_id, limit),
            ).fetchall()

    def update_run(self, user_id: int, run_id: UUID | str, *, status: str,
                   result: dict | None = None, pending_approval: dict | None = None,
                   error_message: str | None = None) -> dict | None:
        with connection() as conn:
            return conn.execute(
                """UPDATE agent_runs SET status=%s,result=%s::jsonb,pending_approval=%s::jsonb,
                          error_message=%s,updated_at=CURRENT_TIMESTAMP
                   WHERE id=%s AND user_id=%s
                   RETURNING id,goal,requested_agents,status,result,pending_approval,error_message,
                             created_at,updated_at""",
                (status, json.dumps(result, default=str) if result is not None else None,
                 json.dumps(pending_approval) if pending_approval is not None else None,
                 error_message, run_id, user_id),
            ).fetchone()

    def append_event(self, user_id: int, run_id: UUID | str, event_type: str,
                     node_name: str, message: str, payload: dict | None = None) -> None:
        with connection() as conn:
            conn.execute(
                """INSERT INTO agent_run_events(run_id,user_id,event_type,node_name,message,payload)
                   SELECT id,user_id,%s,%s,%s,%s::jsonb FROM agent_runs
                   WHERE id=%s AND user_id=%s""",
                (event_type, node_name, message, json.dumps(payload or {}), run_id, user_id),
            )

    def execute_task_action(self, user_id: int, run_id: UUID | str,
                            action_key: str, payload: dict[str, Any]) -> dict:
        """Create a task exactly once. Called only after LangGraph approval resumes."""
        title = str(payload.get("title", "")).strip()
        if not 3 <= len(title) <= 255:
            raise ValueError("Approved task title must contain 3–255 characters.")
        priority = str(payload.get("priority", "MEDIUM")).upper()
        if priority not in {"LOW", "MEDIUM", "HIGH", "URGENT"}:
            priority = "MEDIUM"
        due_at = payload.get("due_at")
        if isinstance(due_at, str) and due_at:
            due_at = datetime.fromisoformat(due_at.replace("Z", "+00:00"))
            if due_at.tzinfo is None:
                raise ValueError("Approved task deadlines must include a timezone.")
        description = str(payload.get("description") or "")[:10000] or None
        with connection() as conn:
            existing = conn.execute(
                """SELECT status,result FROM agent_actions
                   WHERE run_id=%s AND user_id=%s AND action_key=%s FOR UPDATE""",
                (run_id, user_id, action_key),
            ).fetchone()
            if existing and existing["status"] == "EXECUTED":
                return existing["result"]
            if existing and existing["status"] == "REJECTED":
                return {"status": "REJECTED"}
            if not existing:
                inserted = conn.execute(
                    """INSERT INTO agent_actions(run_id,user_id,action_key,action_type,payload,status)
                       SELECT id,user_id,%s,'CREATE_TASK',%s::jsonb,'PENDING'
                       FROM agent_runs WHERE id=%s AND user_id=%s
                       ON CONFLICT(run_id,action_key) DO NOTHING
                       RETURNING id""",
                    (action_key, json.dumps(payload), run_id, user_id),
                ).fetchone()
                if not inserted:
                    existing = conn.execute(
                        """SELECT status,result FROM agent_actions
                           WHERE run_id=%s AND user_id=%s AND action_key=%s FOR UPDATE""",
                        (run_id, user_id, action_key),
                    ).fetchone()
                    if existing and existing["status"] == "EXECUTED":
                        return existing["result"]
                    raise RuntimeError("This agent action is already being processed.")
            task = conn.execute(
                """INSERT INTO tasks(user_id,title,description,status,priority,due_at,created_at,updated_at)
                   SELECT user_id,%s,%s,'TODO',%s,%s,CURRENT_TIMESTAMP,CURRENT_TIMESTAMP
                   FROM agent_runs WHERE id=%s AND user_id=%s
                   RETURNING id,title,description,status,priority,due_at,created_at""",
                (title, description, priority, due_at, run_id, user_id),
            ).fetchone()
            if not task:
                raise LookupError("Agent run not found for this user.")
            result = {"status": "EXECUTED", "task": task}
            conn.execute(
                """UPDATE agent_actions SET status='EXECUTED',result=%s::jsonb,
                          updated_at=CURRENT_TIMESTAMP
                   WHERE run_id=%s AND user_id=%s AND action_key=%s""",
                (json.dumps(result, default=str), run_id, user_id, action_key),
            )
            return result
