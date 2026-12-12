"""Planner orchestration, safe parsing and deterministic schedule validation."""
import json
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import ValidationError

from lifeos_ai.core.config import Settings
from lifeos_ai.schemas.planner import PlannerRequest, PlannerResponse, PlannedTask
from lifeos_ai.services.model_gateway import ModelOutputError, OllamaGateway
from lifeos_ai.services.observability import observe_model_call


PRIORITY_WEIGHT = {"URGENT": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}


def _validate_timezone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unknown timezone: {name}") from exc


def _work_window(request: PlannerRequest, settings: Settings, zone: ZoneInfo):
    start = time.fromisoformat(settings.planner_workday_start)
    end = time.fromisoformat(settings.planner_workday_end)
    if end <= start:
        raise ValueError("Configured workday end must be later than workday start.")
    return (
        datetime.combine(request.planning_date, start, tzinfo=zone),
        datetime.combine(request.planning_date, end, tzinfo=zone),
    )


def _fallback_schedule(
    request: PlannerRequest, settings: Settings, reason: str | None = None
) -> PlannerResponse:
    """Schedule supplied tasks deterministically; never fabricate extracted tasks."""
    zone = _validate_timezone(request.timezone)
    work_start, work_end = _work_window(request, settings, zone)
    cursor = work_start
    remaining = request.available_minutes
    warnings: list[str] = []
    output: list[PlannedTask] = []

    def due_key(task):
        if task.due_at is None:
            return datetime.max.replace(tzinfo=zone)
        if task.due_at.tzinfo is None:
            return task.due_at.replace(tzinfo=zone)
        return task.due_at.astimezone(zone)

    ordered = sorted(
        request.tasks,
        key=lambda task: (due_key(task), -PRIORITY_WEIGHT[task.priority.value]),
    )
    for task in ordered:
        duration = task.estimated_minutes
        if duration > remaining:
            warnings.append(f"Not enough available time to schedule: {task.title}")
            continue
        finish = cursor + timedelta(minutes=duration)
        if finish > work_end:
            warnings.append(f"Task falls outside the configured work window: {task.title}")
            continue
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

    if request.text and not request.tasks:
        warnings.append(
            "Natural-language extraction requires the local LLM; no task was invented by fallback."
        )
    if reason:
        warnings.insert(0, f"Model output was not used: {reason}")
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


def _validate_model_schedule(
    response: PlannerResponse, request: PlannerRequest, settings: Settings
) -> None:
    """Reject model plans that exceed the request or produce unsafe/invalid time blocks."""
    zone = _validate_timezone(request.timezone)
    work_start, work_end = _work_window(request, settings, zone)
    total_minutes = sum(task.estimated_minutes for task in response.tasks)
    if total_minutes > request.available_minutes:
        raise ModelOutputError("Model proposed more work than the user's available minutes.")

    previous_end = None
    seen_source_ids: set[str] = set()
    for task in response.tasks:
        if task.start_at is None or task.end_at is None:
            raise ModelOutputError("Every proposed task must have a start and end time.")
        if task.start_at.tzinfo is None or task.end_at.tzinfo is None:
            raise ModelOutputError("Every proposed schedule time must include a timezone offset.")
        start = task.start_at.astimezone(zone)
        end = task.end_at.astimezone(zone)
        if start.date() != request.planning_date or end.date() != request.planning_date:
            raise ModelOutputError("A proposed task falls outside the requested planning date.")
        if start < work_start or end > work_end or end <= start:
            raise ModelOutputError("A proposed task falls outside the configured work window.")
        actual_minutes = (end - start).total_seconds() / 60
        if abs(actual_minutes - task.estimated_minutes) > 1:
            raise ModelOutputError("A proposed task's time block does not match its estimate.")
        if previous_end is not None and start < previous_end:
            raise ModelOutputError("The proposed schedule contains overlapping or unordered blocks.")
        if task.source_task_id:
            if task.source_task_id in seen_source_ids:
                raise ModelOutputError("The proposed schedule contains a duplicate source task.")
            seen_source_ids.add(task.source_task_id)
        previous_end = end


async def create_plan(request: PlannerRequest, settings: Settings) -> PlannerResponse:
    _validate_timezone(request.timezone)
    if not request.tasks and not request.text:
        raise ValueError("Provide natural-language text or at least one task.")

    gateway = OllamaGateway(settings)
    try:
        with observe_model_call("planner", settings.ollama_model, request.model_dump_json(by_alias=True)) as telemetry:
            result = await gateway.generate_planner_json(
                request.model_dump(by_alias=True, mode="json")
            )
            telemetry["output_text"] = result.content
            telemetry["input_tokens"] = result.prompt_tokens_estimate
            telemetry["success"] = True
        raw = json.loads(result.content)
        if not isinstance(raw, dict):
            raise ModelOutputError("The model response must be a JSON object.")
        raw["model"] = result.model
        raw["provider"] = result.provider
        raw["generatedAt"] = raw.get("generatedAt") or datetime.now(
            _validate_timezone(request.timezone)
        ).isoformat()
        raw["estimatedInputTokens"] = result.prompt_tokens_estimate
        raw["requiresConfirmation"] = True
        raw.setdefault("warnings", [])
        response = PlannerResponse.model_validate(raw)
        _validate_model_schedule(response, request, settings)
        return response
    except (json.JSONDecodeError, ValidationError, ModelOutputError) as exc:
        return _fallback_schedule(request, settings, str(exc))
