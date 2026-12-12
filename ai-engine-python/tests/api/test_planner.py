from datetime import datetime
from zoneinfo import ZoneInfo

from lifeos_ai.schemas.planner import PlannerResponse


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
        json={"cases": [{"summary": "ok", "tasks": [{"priority": "URGENT"}],
                         "requiresConfirmation": True}]},
    )
    assert response.status_code == 200
    assert response.json()["schema_valid_rate"] == 1.0
    assert response.json()["urgent_rate"] == 1.0


def test_model_configuration_endpoint_requires_internal_token(client):
    response = client.get("/internal/v1/planner/model")
    assert response.status_code == 401


def test_model_configuration_endpoint_returns_configured_model(client):
    response = client.get(
        "/internal/v1/planner/model",
        headers={"X-Internal-Service-Token": "test-internal-token"},
    )
    assert response.status_code == 200
    assert response.json()["provider"] == "ollama"
    assert response.json()["model"] == "qwen2.5:3b"


def test_planner_endpoint_requires_internal_token(client):
    response = client.post(
        "/internal/v1/planner/plan",
        json={"text": "Plan my day", "planningDate": "2026-12-12",
              "availableMinutes": 120, "timezone": "Asia/Kolkata"},
    )
    assert response.status_code == 401


def test_planner_endpoint_returns_validated_proposal(client, monkeypatch):
    async def fake_create_plan(_request, _settings):
        return PlannerResponse(
            model="test-model",
            provider="ollama",
            generatedAt=datetime(2026, 12, 12, 9, 0, tzinfo=ZoneInfo("Asia/Kolkata")),
            estimatedInputTokens=20,
            tasks=[],
            summary="Prepared a proposed daily plan.",
            requiresConfirmation=True,
        )

    monkeypatch.setattr("lifeos_ai.api.routes.planner.create_plan", fake_create_plan)
    response = client.post(
        "/internal/v1/planner/plan",
        headers={"X-Internal-Service-Token": "test-internal-token"},
        json={"text": "Plan my day", "planningDate": "2026-12-12",
              "availableMinutes": 120, "timezone": "Asia/Kolkata"},
    )
    assert response.status_code == 200
    assert response.json()["requiresConfirmation"] is True
    assert response.json()["model"] == "test-model"
