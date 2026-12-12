def test_planner_evaluation_requires_internal_token(client):
    response = client.post(
        "/internal/v1/planner/evaluate",
        json={"cases": [{"summary": "ok", "tasks": [], "requiresConfirmation": True}]},
    )
    assert response.status_code == 401


def test_planner_evaluation_returns_contract_metrics(client):
    response = client.post(
        "/internal/v1/planner/evaluate",
        headers={"X-Internal-Service-Token": "test-internal-token"},
        json={
            "cases": [
                {"summary": "ok", "tasks": [{"priority": "URGENT"}], "requiresConfirmation": True}
            ]
        },
    )
    assert response.status_code == 200
    assert response.json()["schema_valid_rate"] == 1.0
    assert response.json()["urgent_rate"] == 1.0
