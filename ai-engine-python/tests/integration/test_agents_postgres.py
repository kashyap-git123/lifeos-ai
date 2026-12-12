"""PostgreSQL integration coverage for agent history, ownership and idempotent actions."""
import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from lifeos_ai.services.agent_store import AgentStore
from lifeos_ai.services.knowledge_store import connection

pytestmark = pytest.mark.skipif(
    not os.getenv("LIFEOS_DATABASE_URL") or os.getenv("LIFEOS_AGENT_SCHEMA_ENABLED") != "1",\n    reason="Requires PostgreSQL integration service with Phase 11 schema"
)


def test_agent_runs_are_user_scoped_and_approved_actions_are_idempotent():
    store = AgentStore()
    now = datetime.now(timezone.utc)
    with connection() as conn:
        user_ids = []
        for suffix in ("agent-a", "agent-b"):
            row = conn.execute(
                """INSERT INTO users(email,password_hash,full_name,created_at,updated_at)
                   VALUES(%s,'test-hash','Agent Test',%s,%s) RETURNING id""",
                (f"{suffix}@example.test", now, now),
            ).fetchone()
            user_ids.append(row["id"])
    owner_a, owner_b = user_ids
    run = store.create_run(owner_a, "Create a task for project review", ["task"])
    try:
        assert store.get_run(owner_a, run["id"]) is not None
        assert store.get_run(owner_b, run["id"]) is None
        assert store.list_runs(owner_b) == []
        store.append_event(owner_a, run["id"], "INFO", "test", "Run created.", {})
        payload = {"title": "Project review", "description": "Review milestones",
                   "priority": "HIGH", "due_at": None}
        first = store.execute_task_action(owner_a, run["id"], "task-1", payload)
        second = store.execute_task_action(owner_a, run["id"], "task-1", payload)
        assert first["task"]["id"] == second["task"]["id"]
        assert store.get_run(owner_a, run["id"])["events"][0]["message"] == "Run created."
    finally:
        with connection() as conn:
            conn.execute("DELETE FROM users WHERE id = ANY(%s)", (user_ids,))
