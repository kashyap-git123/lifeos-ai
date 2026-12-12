import pytest

from lifeos_ai.core.config import Settings
from lifeos_ai.services.agent_model import AgentModel


class StubAgentModel(AgentModel):
    def __init__(self):
        super().__init__(Settings())
        self.responses = [
            {"tool_calls": [{"function": {"name": "list_my_tasks", "arguments": {"limit": 5}}}]},
            {"content": "You have two open tasks."},
        ]

    async def _chat(self, messages, tools=None):
        return self.responses.pop(0)


@pytest.mark.asyncio
async def test_ollama_tool_calling_dispatches_allowlisted_function_and_returns_answer():
    model = StubAgentModel()
    calls = []

    async def dispatch(name, arguments):
        calls.append((name, arguments))
        return {"tasks": [{"id": 1, "title": "Review sprint"}]}

    answer, results = await model.tool_conversation(
        "You are a task agent.", "Review my open tasks.", [], dispatch
    )
    assert answer == "You have two open tasks."
    assert calls == [("list_my_tasks", {"limit": 5})]
    assert results[0]["tool"] == "list_my_tasks"


@pytest.mark.asyncio
async def test_route_summary_uses_local_model():
    class SummaryModel(AgentModel):
        async def _chat(self, messages, tools=None):
            return {"content": "Three workers completed; one task is awaiting approval."}

    result = await SummaryModel(Settings()).route_summary("workflow output")
    assert "Three workers completed" in result
