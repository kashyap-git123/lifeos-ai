def test_agent_tools_require_internal_token(client):
    response = client.get("/internal/v1/agents/tools")
    assert response.status_code == 401


def test_agent_tools_are_allowlisted(client):
    response = client.get(
        "/internal/v1/agents/tools", headers={"X-Internal-Service-Token": "test-internal-token"}
    )
    assert response.status_code == 200
    names = {item["name"] for item in response.json()["tools"]}
    assert names == {"propose_tasks", "knowledge_search", "research_synthesis"}
