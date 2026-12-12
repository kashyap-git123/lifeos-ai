import json
from pathlib import Path

from lifeos_ai.services.evaluation_metrics import aggregate_cases


def test_phase14_golden_dataset_is_valid_and_repeatable():
    path = Path(__file__).parents[2] / "data" / "evaluation" / "phase14_rag_agent_golden.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    first = aggregate_cases(cases, 10)
    second = aggregate_cases(cases, 10)
    assert len(cases) >= 8
    assert first == second
    assert first["metrics"]["agent_workflow_passed"] == 1.0
    assert first["metrics"]["recall_at_k"] > 0.0
