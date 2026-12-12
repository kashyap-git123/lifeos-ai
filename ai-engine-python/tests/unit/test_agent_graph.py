from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import MemorySaver

from lifeos_ai.core.config import Settings
from lifeos_ai.services.agent_graph import build_agent_graph


class FakeStore:
    def __init__(self):
        self.events = []
        self.executed = []

    def append_event(self, *args, **kwargs):
        self.events.append((args, kwargs))

    def execute_task_action(self, user_id, run_id, action_key, payload):
        result = {"status": "EXECUTED", "task": {"id": 321, "title": payload["title"]}}
        self.executed.append(result)
        return result


class FakeModel:
    async def route(self, goal, allowed):
        return ["task"]

    async def tool_conversation(self, system, prompt, tools, dispatch):
        await dispatch("propose_task", {"title": "Prepare sprint review", "priority": "HIGH"})
        return "I prepared a task proposal for approval.", [{"tool": "propose_task"}]

    async def route_summary(self, prompt):
        return "Workflow finished and summarized."


class FakeKnowledge:
    async def ask(self, *args, **kwargs):
        raise AssertionError("Knowledge worker should not run for this test.")


class FakeMCP:
    async def discover(self):
        return []


@pytest.mark.asyncio
async def test_graph_pauses_for_approval_and_executes_only_after_resume():
    store = FakeStore()
    graph = build_agent_graph(Settings(), store, FakeModel(), FakeKnowledge(), FakeMCP()).compile(
        checkpointer=MemorySaver()
    )
    run_id = str(uuid4())
    config = {"configurable": {"thread_id": run_id}}
    state = await graph.ainvoke({
        "user_id": 5, "run_id": run_id, "goal": "Create a task for sprint review",
        "requested_agents": ["task"], "worker_outputs": {}, "pending_actions": [], "execution_results": [],
    }, config)
    assert state.get("__interrupt__")
    assert store.executed == []
    resumed = await graph.ainvoke(Command(resume={"approved": True}), config)
    assert resumed["final_result"]["status"] == "COMPLETED"
    assert len(store.executed) == 1
    assert store.executed[0]["task"]["id"] == 321


from langgraph.types import Command
