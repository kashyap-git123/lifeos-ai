from datetime import date

import pytest

from lifeos_ai.core.config import Settings
from lifeos_ai.schemas.planner import PlannerRequest
from lifeos_ai.services.planner import _fallback_schedule, _validate_timezone


def test_fallback_schedules_urgent_before_low():
    req = PlannerRequest(
        planningDate=date(2026, 12, 12),
        timezone="Asia/Kolkata",
        availableMinutes=180,
        tasks=[
            {"title": "Low priority later", "priority": "LOW", "estimatedMinutes": 30},
            {"title": "Urgent deadline", "priority": "URGENT", "estimatedMinutes": 45},
        ],
    )
    result = _fallback_schedule(req, Settings())
    assert result.tasks[0].title == "Urgent deadline"
    assert result.requires_confirmation is True
    assert sum(t.estimated_minutes for t in result.tasks) <= 180


def test_natural_language_without_ollama_warns():
    req = PlannerRequest(
        planningDate=date(2026, 12, 12), text="Remind me to submit the report", timezone="UTC"
    )
    result = _fallback_schedule(req, Settings())
    assert result.tasks == []
    assert any("requires the local LLM" in w for w in result.warnings)


def test_unknown_timezone_rejected():
    with pytest.raises(ValueError):
        _validate_timezone("Mars/Olympus")
