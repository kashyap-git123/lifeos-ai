import asyncio
import json
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from lifeos_ai.core.config import Settings
from lifeos_ai.schemas.planner import PlannerRequest, PlannerResponse
from lifeos_ai.services.model_gateway import ModelOutputError, ModelResult
from lifeos_ai.services.planner import (
    _fallback_schedule,
    _validate_model_schedule,
    _validate_timezone,
    create_plan,
)


def test_fallback_schedules_urgent_before_low():
    request = PlannerRequest(
        planningDate=date(2026, 12, 12),
        timezone="Asia/Kolkata",
        availableMinutes=180,
        tasks=[
            {"title": "Low priority later", "priority": "LOW", "estimatedMinutes": 30},
            {"title": "Urgent deadline", "priority": "URGENT", "estimatedMinutes": 45},
        ],
    )
    result = _fallback_schedule(request, Settings())
    assert result.tasks[0].title == "Urgent deadline"
    assert result.requires_confirmation is True
    assert sum(task.estimated_minutes for task in result.tasks) <= 180


def test_fallback_does_not_truncate_task_when_available_time_is_insufficient():
    request = PlannerRequest(
        planningDate=date(2026, 12, 12),
        timezone="Asia/Kolkata",
        availableMinutes=30,
        tasks=[{"title": "Long task", "priority": "HIGH", "estimatedMinutes": 60}],
    )
    result = _fallback_schedule(request, Settings())
    assert result.tasks == []
    assert any("Not enough available time" in warning for warning in result.warnings)


def test_natural_language_without_ollama_never_invents_tasks():
    request = PlannerRequest(
        planningDate=date(2026, 12, 12),
        text="Remind me to submit the report",
        timezone="UTC",
    )
    result = _fallback_schedule(request, Settings())
    assert result.tasks == []
    assert any("requires the local LLM" in warning for warning in result.warnings)


def test_unknown_timezone_rejected():
    with pytest.raises(ValueError):
        _validate_timezone("Mars/Olympus")


def test_model_schedule_rejects_overlapping_blocks():
    request = PlannerRequest(
        planningDate=date(2026, 12, 12),
        timezone="Asia/Kolkata",
        availableMinutes=120,
        tasks=[],
    )
    zone = ZoneInfo("Asia/Kolkata")
    first_start = datetime(2026, 12, 12, 9, 0, tzinfo=zone)
    first_end = datetime(2026, 12, 12, 10, 0, tzinfo=zone)
    response = PlannerResponse(
        model="qwen2.5:3b",
        provider="ollama",
        generatedAt=first_start,
        estimatedInputTokens=100,
        tasks=[
            {"title": "Task one", "priority": "HIGH", "estimatedMinutes": 60,
             "startAt": first_start, "endAt": first_end, "rationale": "First block"},
            {"title": "Task two", "priority": "MEDIUM", "estimatedMinutes": 60,
             "startAt": datetime(2026, 12, 12, 9, 30, tzinfo=zone),
             "endAt": datetime(2026, 12, 12, 10, 30, tzinfo=zone), "rationale": "Overlapping block"},
        ],
        summary="Two proposed task blocks",
        requiresConfirmation=True,
    )
    with pytest.raises(ModelOutputError, match="overlapping"):
        _validate_model_schedule(response, request, Settings())


def test_model_schedule_rejects_blocks_outside_work_window():
    request = PlannerRequest(
        planningDate=date(2026, 12, 12),
        timezone="Asia/Kolkata",
        availableMinutes=60,
        tasks=[],
    )
    zone = ZoneInfo("Asia/Kolkata")
    response = PlannerResponse(
        model="qwen2.5:3b",
        provider="ollama",
        generatedAt=datetime(2026, 12, 12, 8, 0, tzinfo=zone),
        estimatedInputTokens=10,
        tasks=[{
            "title": "Early task", "priority": "HIGH", "estimatedMinutes": 30,
            "startAt": datetime(2026, 12, 12, 8, 0, tzinfo=zone),
            "endAt": datetime(2026, 12, 12, 8, 30, tzinfo=zone),
            "rationale": "Outside configured work hours",
        }],
        summary="One proposed task",
        requiresConfirmation=True,
    )
    with pytest.raises(ModelOutputError, match="work window"):
        _validate_model_schedule(response, request, Settings())


def test_malformed_model_json_falls_back_without_claiming_inference(monkeypatch):
    class FakeGateway:
        async def generate_planner_json(self, _payload):
            return ModelResult("not-json", "qwen2.5:3b", "ollama", 12)

    monkeypatch.setattr("lifeos_ai.services.planner.OllamaGateway", lambda _settings: FakeGateway())
    request = PlannerRequest(
        planningDate=date(2026, 12, 12),
        timezone="Asia/Kolkata",
        availableMinutes=120,
        tasks=[{"title": "Review notes", "priority": "MEDIUM", "estimatedMinutes": 30}],
    )
    result = asyncio.run(create_plan(request, Settings()))
    assert result.provider == "local"
    assert result.tasks[0].title == "Review notes"
    assert any("Model output was not used" in warning for warning in result.warnings)
