"""Planner orchestration, safe parsing and deterministic scheduling checks."""

import json
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import ValidationError

from lifeos_ai.core.config import Settings
from lifeos_ai.schemas.planner import PlannedTask, PlannerRequest, PlannerResponse
from lifeos_ai.services.model_gateway import ModelOutputError, OllamaGateway


def _validate_timezone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unknown timezone: {name}") from exc


def _fallback_schedule(request: PlannerRequest, settings: Settings) -> PlannerResponse:
    zone = _validate_timezone(request.timezone)
    cursor = datetime.combine(
        request.planning_date, time.fromisoformat(settings.planner_workday_start), tzinfo=zone
    )
    end_day = datetime.combine(
        request.planning_date, time.fromisoformat(settings.planner_workday_end), tzinfo=zone
    )

    def due_key(task):
        if task.due_at is None:
            return datetime.max.replace(tzinfo=zone)
        return (
            task.due_at.replace(tzinfo=zone)
            if task.due_at.tzinfo is None
            else task.due_at.astimezone(zone)
        )

    ordered = sorted(
        request.tasks,
        key=lambda t: (
            due_key(t),
            -{"URGENT": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}[t.priority.value],
        ),
    )
    output = []
    warnings = []
    remaining = request.available_minutes
    for task in ordered:
        duration = task.estimated_minutes
        if duration > remaining:
            warnings.append(f"Not enough available time to schedule: {task.title}")
            continue
        if cursor + timedelta(minutes=duration) > end_day:
            warnings.append(f"Task falls outside the configured work window: {task.title}")
            continue
        finish = cursor + timedelta(minutes=duration)
        output.append(
            PlannedTask(
                sourceTaskId=task.id,
                title=task.title,
                description=task.description,
                priority=task.priority,
                dueAt=task.due_at,
                estimatedMinutes=duration,
                startAt=cursor,
                endAt=finish,
                rationale="Scheduled by due date and priority using the deterministic local fallback.",
            )
        )
        cursor = finish + timedelta(minutes=10)
        remaining -= duration
    if request.text:
        warnings.append(
            "Natural-language task extraction requires the local LLM; this fallback schedules only the supplied tasks."
        )
    return PlannerResponse(
        model="deterministic-fallback",
        provider="local",
        generatedAt=datetime.now(zone),
        estimatedInputTokens=0,
        tasks=output,
        summary=f"Prepared {len(output)} proposed task block(s) for {request.planning_date}.",
        requiresConfirmation=True,
        warnings=warnings,
    )


async def create_plan(request: PlannerRequest, settings: Settings) -> PlannerResponse:
    _validate_timezone(request.timezone)
    if not request.tasks and not request.text:
        raise ValueError("Provide natural-language text or at least one task.")
    gateway = OllamaGateway(settings)
    try:
        result = await gateway.generate_planner_json(request.model_dump(by_alias=True, mode="json"))
        raw = json.loads(result.content)
        raw["model"] = result.model
        raw["provider"] = result.provider
        raw["generatedAt"] = (
            raw.get("generatedAt") or datetime.now(_validate_timezone(request.timezone)).isoformat()
        )
        raw["estimatedInputTokens"] = result.prompt_tokens_estimate
        raw["requiresConfirmation"] = True
        raw.setdefault("warnings", [])
        response = PlannerResponse.model_validate(raw)
        if sum(t.estimated_minutes for t in response.tasks) > request.available_minutes:
            raise ModelOutputError("Model proposed more work than the user's available minutes.")
        return response
    except (json.JSONDecodeError, ValidationError, ModelOutputError):
        return _fallback_schedule(request, settings)
