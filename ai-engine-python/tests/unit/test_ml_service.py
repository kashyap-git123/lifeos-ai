import numpy as np
import pandas as pd
import pytest

from lifeos_ai.schemas.ml import ProductivityFeatures
from lifeos_ai.services.ml import (
    FEATURES,
    build_productivity_dataset,
    clean_and_engineer,
    explain_productivity,
    predict_productivity,
    train_models,
)


@pytest.fixture(autouse=True)
def clear_model_cache():
    train_models.cache_clear()
    yield
    train_models.cache_clear()


def valid_features() -> ProductivityFeatures:
    return ProductivityFeatures(
        tasksPlanned=6,
        focusHours=4.5,
        interruptions=3,
        overdueTasks=1,
        estimatedMinutes=240,
        previousCompletionRate=0.75,
    )


def test_dataset_is_reproducible_and_contains_expected_targets():
    first = build_productivity_dataset(300, 7)
    second = build_productivity_dataset(300, 7)
    assert first.equals(second)
    assert len(first) == 300
    assert set(first["completion_likely"].unique()) <= {0, 1}
    assert first["actual_completion_minutes"].gt(0).all()


def test_dataset_rejects_too_few_rows():
    with pytest.raises(ValueError):
        build_productivity_dataset(99)


def test_cleaning_deduplicates_imputes_and_engineers_features():
    frame = pd.DataFrame({
        "tasks_planned": [4, 4, 0],
        "focus_hours": [2.0, 2.0, np.nan],
        "interruptions": [2, 2, 3],
        "overdue_tasks": [1, 1, 0],
        "estimated_minutes": [120, 120, 90],
        "previous_completion_rate": [0.7, 0.7, 0.6],
        "completion_rate": [0.5, 0.5, 0.8],
        "completion_likely": [0, 0, 1],
        "actual_completion_minutes": [130.0, 130.0, 100.0],
    })
    cleaned = clean_and_engineer(frame)
    assert len(cleaned) == 2
    assert cleaned["focus_hours"].notna().all()
    assert cleaned["tasks_planned"].min() == 1
    assert set(FEATURES).issubset(cleaned.columns)


def test_cleaning_rejects_empty_frame():
    with pytest.raises(ValueError):
        clean_and_engineer(pd.DataFrame())


def test_classifier_regressor_and_clustering_have_held_out_metrics():
    metrics = train_models()["metrics"]
    assert metrics["datasetRows"] == 1400
    assert metrics["trainRows"] == 1120
    assert metrics["testRows"] == 280
    assert 0 <= metrics["classification"]["accuracy"] <= 1
    assert 0 <= metrics["classification"]["f1"] <= 1
    assert 0 <= metrics["classification"]["rocAuc"] <= 1
    assert metrics["regression"]["maeMinutes"] >= 0
    assert metrics["regression"]["rmseMinutes"] >= 0
    assert -1 <= metrics["regression"]["r2"] <= 1
    assert -1 <= metrics["clustering"]["silhouette"] <= 1


def test_prediction_contract_and_range():
    result = predict_productivity(valid_features())
    assert 0 <= result["completionProbability"] <= 1
    assert result["predictedActualMinutes"] > 0
    assert 0 <= result["cluster"] < 4
    assert result["modelVersion"] == "productivity-synthetic-v1"


def test_shap_explanation_has_one_local_impact_per_feature():
    result = explain_productivity(valid_features())
    assert len(result["shapValues"]) == len(FEATURES)
    assert result["baseMinutes"] > 0
    assert all("impactMinutes" in item for item in result["shapValues"])
