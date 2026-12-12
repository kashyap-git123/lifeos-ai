def test_agent_routes_require_internal_token(client):
    assert client.get("/internal/v1/agents/runs?user_id=1").status_code == 401
    assert client.get("/internal/v1/agents/mcp/tools").status_code == 401


def test_agent_routes_are_registered(client):
    from lifeos_ai.main import app
    paths = set(app.openapi()["paths"])
    assert "/internal/v1/agents/runs" in paths
    assert "/internal/v1/agents/runs/{run_id}" in paths
    assert "/internal/v1/agents/runs/{run_id}/approval" in paths
    assert "/internal/v1/agents/mcp/tools" in paths


def test_agent_request_rejects_duplicate_workers():
    import pytest
    from pydantic import ValidationError
    from lifeos_ai.schemas.agents import AgentRunCreateRequest
    with pytest.raises(ValidationError):
        AgentRunCreateRequest(goal="Research my uploaded project notes", agents=["research", "research"])


def test_agent_request_rejects_unknown_workers():
    import pytest
    from pydantic import ValidationError
    from lifeos_ai.schemas.agents import AgentRunCreateRequest
    with pytest.raises(ValidationError):
        AgentRunCreateRequest(goal="Research my uploaded project notes", agents=["shell"])
