from datetime import UTC, datetime

import pytest

from lifeos_ai.schemas.task_interpretation import TaskInterpretationRequest
from lifeos_ai.services.task_interpreter import interpret_task


def request(text):
    return TaskInterpretationRequest.model_validate({"userContext": {"userId": 7}, "text": text})


def test_extracts_title_priority_and_explicit_iso_date():
    x = interpret_task(
        request("Remind me to finish the API assignment by 2027-01-15 and make it high priority")
    ).suggestions[0]
    assert (
        x.title == "finish the API assignment"
        and x.priority.value == "HIGH"
        and x.due_at == datetime(2027, 1, 15, 23, 59, tzinfo=UTC)
    )


def test_does_not_guess_relative_weekday_date():
    x = interpret_task(request("Finish my assignment by Friday and make it urgent")).suggestions[0]
    assert x.due_at is None and x.priority.value == "URGENT"


def test_default_priority_is_medium():
    x = interpret_task(request("Read the architecture document")).suggestions[0]
    assert x.priority.value == "MEDIUM" and x.confidence == 0.45


def test_rejects_blank_text():
    with pytest.raises(ValueError):
        request("   ")
