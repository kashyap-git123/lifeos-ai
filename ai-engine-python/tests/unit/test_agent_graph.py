from uuid import uuid4

import pytest
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from lifeos_ai.core.config import Settings
from lifeos_ai.services.agent_graph import build_agent_graph
from lifeos_ai.services.knowledge_embeddings import EmbeddingUnavailable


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



from lifeos_ai.schemas.knowledge import KnowledgeAnswer


class GoodKnowledge:
    def __init__(self, fail_once=False):
        self.calls = 0
        self.fail_once = fail_once

    async def ask(self, *args, **kwargs):
        self.calls += 1
        if self.fail_once and self.calls == 1:
            raise EmbeddingUnavailable("temporary embedding service outage")
        return KnowledgeAnswer(answer="The private notes describe the project milestones.",
                               citations=[], retrieval={"retrieved_chunks": 2},
                               warnings=["No document citation was returned."])


class KnowledgeModel(FakeModel):
    async def route(self, goal, allowed):
        return ["knowledge"]


class ResearchModel(FakeModel):
    async def route(self, goal, allowed):
        return ["research"]

    async def tool_conversation(self, system, prompt, tools, dispatch):
        result = await dispatch("search_personal_knowledge", {"query": "project milestones"})
        return "Research summary grounded in personal knowledge.", [
            {"tool": "search_personal_knowledge", "result": result}
        ]


@pytest.mark.asyncio
async def test_knowledge_worker_uses_private_knowledge_service():
    store = FakeStore()
    knowledge = GoodKnowledge()
    graph = build_agent_graph(Settings(), store, KnowledgeModel(), knowledge, FakeMCP()).compile(
        checkpointer=MemorySaver()
    )
    run_id = str(uuid4())
    result = await graph.ainvoke({
        "user_id": 5, "run_id": run_id, "goal": "Search my uploaded documents for milestones",
        "requested_agents": ["knowledge"], "worker_outputs": {}, "pending_actions": [],
        "execution_results": [],
    }, {"configurable": {"thread_id": run_id}})
    assert result["worker_outputs"]["knowledge"]["answer"].startswith("The private notes")
    assert knowledge.calls == 1


@pytest.mark.asyncio
async def test_research_worker_calls_private_knowledge_tool():
    store = FakeStore()
    knowledge = GoodKnowledge()
    graph = build_agent_graph(Settings(), store, ResearchModel(), knowledge, FakeMCP()).compile(
        checkpointer=MemorySaver()
    )
    run_id = str(uuid4())
    result = await graph.ainvoke({
        "user_id": 5, "run_id": run_id, "goal": "Research the milestones in my project notes",
        "requested_agents": ["research"], "worker_outputs": {}, "pending_actions": [],
        "execution_results": [],
    }, {"configurable": {"thread_id": run_id}})
    assert result["worker_outputs"]["research"]["answer"].startswith("Research summary")
    assert knowledge.calls == 1


@pytest.mark.asyncio
async def test_worker_retry_policy_recovers_from_transient_knowledge_error():
    store = FakeStore()
    knowledge = GoodKnowledge(fail_once=True)
    graph = build_agent_graph(Settings(), store, KnowledgeModel(), knowledge, FakeMCP()).compile(
        checkpointer=MemorySaver()
    )
    run_id = str(uuid4())
    result = await graph.ainvoke({
        "user_id": 5, "run_id": run_id, "goal": "Search my uploaded documents for milestones",
        "requested_agents": ["knowledge"], "worker_outputs": {}, "pending_actions": [],
        "execution_results": [],
    }, {"configurable": {"thread_id": run_id}})
    assert result["final_result"]["status"] == "COMPLETED"
    assert knowledge.calls == 2
