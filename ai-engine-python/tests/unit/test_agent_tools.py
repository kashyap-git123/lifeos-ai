from unittest.mock import patch
from uuid import uuid4

import pytest

from lifeos_ai.services.agent_store import AgentStore
from lifeos_ai.services.agent_tools import AgentToolDispatcher, TASK_TOOLS


def test_task_tool_schema_exposes_proposal_not_direct_create():
    names = [tool["function"]["name"] for tool in TASK_TOOLS]
    assert names == ["list_my_tasks", "propose_task"]
    assert "create_task" not in names


@pytest.mark.asyncio
async def test_propose_task_queues_action_without_executing_it():
    dispatcher = AgentToolDispatcher(7, uuid4(), AgentStore())
    result = await dispatcher("propose_task", {"title": "Review sprint backlog", "priority": "HIGH"})
    assert result["status"] == "WAITING_FOR_HUMAN_APPROVAL"
    assert len(dispatcher.pending_actions) == 1
    assert dispatcher.pending_actions[0]["payload"]["title"] == "Review sprint backlog"


@pytest.mark.asyncio
async def test_propose_task_rejects_timezone_free_deadline():
    dispatcher = AgentToolDispatcher(7, uuid4(), AgentStore())
    result = await dispatcher("propose_task", {"title": "Review sprint backlog", "due_at": "2026-12-20T12:00:00"})
    assert "timezone" in result["error"]


@pytest.mark.asyncio
async def test_unknown_tool_is_denied():
    dispatcher = AgentToolDispatcher(7, uuid4(), AgentStore())
    result = await dispatcher("run_shell", {"command": "whoami"})
    assert "not registered" in result["error"]


def test_task_queries_always_bind_authenticated_owner():
    with patch("lifeos_ai.services.agent_tools.connection") as connect:
        cursor = connect.return_value.__enter__.return_value
        cursor.execute.return_value.fetchall.return_value = []
        from lifeos_ai.services.agent_tools import list_user_tasks
        list_user_tasks(99, status="TODO")
        assert cursor.execute.call_args.args[1] == (99, "TODO", 10)
