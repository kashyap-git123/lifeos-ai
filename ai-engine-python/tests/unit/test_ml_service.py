from lifeos_ai.schemas.ml import ProductivityFeatures
from lifeos_ai.services.ml import (
    build_productivity_dataset,
    predict_productivity,
)


def test_productivity_dataset_is_reproducible_and_engineered():
    first = build_productivity_dataset(120, 42)
    second = build_productivity_dataset(120, 42)
    assert first.equals(second)
    assert "focus_per_task" in first.columns
    assert first["completion_likely"].isin([0, 1]).all()


def test_prediction_has_valid_contract():
    request = ProductivityFeatures(
        tasksPlanned=5,
        focusHours=4,
        interruptions=2,
        overdueTasks=1,
        estimatedMinutes=180,
        previousCompletionRate=0.7,
    )
    result = predict_productivity(request)
    assert 0 <= result["completionProbability"] <= 1
    assert result["predictedActualMinutes"] > 0
    assert result["modelVersion"] == "productivity-synthetic-v1"
