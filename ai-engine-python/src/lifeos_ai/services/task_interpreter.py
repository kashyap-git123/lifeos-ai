"""Conservative deterministic task interpreter; LLM integration is deferred to Phase 8."""

import re
from datetime import UTC, datetime, time

from lifeos_ai.schemas.task_interpretation import (
    Priority,
    TaskInterpretationRequest,
    TaskInterpretationResponse,
    TaskSuggestion,
)

_ISO_DATE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
_LEADING = re.compile(
    r"^(please\s+)?(remind me to|remember to|add a task to|create a task to|i need to|i have to|todo:?|task:?)\s+",
    re.I,
)
_WEEKDAY = re.compile(
    r"\b(by|before|on)\s+(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
    re.I,
)
_PRIORITY_PHRASES = re.compile(
    r"\b(and\s+)?(make it|mark it|set priority to)?\s*(low|medium|normal|high|urgent)\s*(priority)?\b",
    re.I,
)


def _priority(text: str) -> Priority:
    s = text.lower()
    if re.search(r"\b(urgent|asap|immediately|critical)\b", s):
        return Priority.URGENT
    if re.search(r"\b(high priority|make it high|important)\b", s):
        return Priority.HIGH
    if re.search(r"\b(low priority|make it low)\b", s):
        return Priority.LOW
    if re.search(r"\b(medium priority|normal priority)\b", s):
        return Priority.MEDIUM
    return Priority.MEDIUM


def _due_at(text: str):
    m = _ISO_DATE.search(text)
    if not m:
        return None
    try:
        day = datetime.strptime(m.group(1), "%Y-%m-%d").date()
    except ValueError:
        return None
    return datetime.combine(day, time(23, 59), tzinfo=UTC)


def _title(text: str) -> str:
    v = _LEADING.sub("", text.strip())
    v = _ISO_DATE.sub("", v)
    v = _PRIORITY_PHRASES.sub("", v)
    v = _WEEKDAY.sub("", v)
    v = re.sub(r"\s+", " ", v).strip(" ,.;:-")
    v = re.sub(r"\b(and|by|before|on)\s*$", "", v, flags=re.I).strip(" ,.;:-")
    return (v if len(v) >= 3 else text.strip())[:240]


def interpret_task(request: TaskInterpretationRequest) -> TaskInterpretationResponse:
    due = _due_at(request.text)
    explicit = bool(
        re.search(
            r"\b(urgent|asap|critical|high priority|make it high|important|low priority|make it low)\b",
            request.text,
            re.I,
        )
    )
    confidence = 0.78 if due and explicit else 0.68 if due else 0.60 if explicit else 0.45
    return TaskInterpretationResponse(
        suggestions=[
            TaskSuggestion(
                title=_title(request.text),
                description=None,
                priority=_priority(request.text),
                due_at=due,
                confidence=confidence,
            )
        ],
        requires_confirmation=True,
    )
