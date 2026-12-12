"""Reproducible synthetic productivity ML pipeline.

No personal task history is read or used. Predictions are demonstrations until
retrained and validated on consented, representative data.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
import shap
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from lifeos_ai.schemas.ml import ProductivityFeatures

MODEL_VERSION = "productivity-synthetic-v1"
FEATURES = [
    "tasks_planned",
    "focus_hours",
    "interruptions",
    "overdue_tasks",
    "estimated_minutes",
    "previous_completion_rate",
    "focus_per_task",
    "interruption_rate",
    "overdue_ratio",
    "planned_load_hours",
]


def build_productivity_dataset(rows: int = 1400, seed: int = 42) -> pd.DataFrame:
    """Build deterministic, labelled synthetic daily productivity observations."""
    if rows < 100:
        raise ValueError("At least 100 rows are required for a useful train/test split.")
    rng = np.random.default_rng(seed)
    planned = rng.integers(2, 13, size=rows)
    focus = rng.uniform(0.5, 8.0, size=rows)
    interruptions = rng.poisson(4.0, size=rows).clip(0, 18)
    overdue = rng.poisson(1.3, size=rows).clip(0, 8)
    estimated = rng.integers(30, 481, size=rows)
    previous = rng.beta(5, 2, size=rows)
    logit = (
        -0.55 + 0.28 * focus - 0.075 * interruptions - 0.19 * overdue
        + 1.05 * previous - 0.035 * planned
    )
    probability = 1.0 / (1.0 + np.exp(-logit))
    completed = rng.binomial(planned, probability)
    completion_rate = completed / planned
    actual = estimated * (
        1 + 0.035 * interruptions + 0.12 * overdue - 0.035 * focus - 0.12 * previous
    ) + rng.normal(0, 22, size=rows)
    frame = pd.DataFrame({
        "tasks_planned": planned,
        "focus_hours": focus,
        "interruptions": interruptions,
        "overdue_tasks": overdue,
        "estimated_minutes": estimated,
        "previous_completion_rate": previous,
        "tasks_completed": completed,
        "completion_rate": completion_rate,
        "completion_likely": (completion_rate >= 0.7).astype(int),
        "actual_completion_minutes": actual.clip(10, None),
    })
    return clean_and_engineer(frame)


def clean_and_engineer(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows, normalize invalid numeric values, and derive predictors."""
    if frame.empty:
        raise ValueError("Productivity dataset cannot be empty.")
    cleaned = frame.copy().drop_duplicates().reset_index(drop=True)
    numeric = cleaned.select_dtypes(include="number").columns
    cleaned[numeric] = cleaned[numeric].replace([np.inf, -np.inf], np.nan)
    cleaned[numeric] = cleaned[numeric].fillna(cleaned[numeric].median())
    if cleaned[numeric].isna().any().any():
        raise ValueError("Numeric columns contain no usable values for median imputation.")
    cleaned["tasks_planned"] = cleaned["tasks_planned"].clip(lower=1)
    cleaned["focus_per_task"] = cleaned["focus_hours"] / cleaned["tasks_planned"]
    cleaned["interruption_rate"] = cleaned["interruptions"] / cleaned["tasks_planned"]
    cleaned["overdue_ratio"] = cleaned["overdue_tasks"] / cleaned["tasks_planned"]
    cleaned["planned_load_hours"] = cleaned["estimated_minutes"] / 60.0
    return cleaned


def _feature_row(payload: ProductivityFeatures) -> pd.DataFrame:
    values = {
        "tasks_planned": payload.tasksPlanned,
        "focus_hours": payload.focusHours,
        "interruptions": payload.interruptions,
        "overdue_tasks": payload.overdueTasks,
        "estimated_minutes": payload.estimatedMinutes,
        "previous_completion_rate": payload.previousCompletionRate,
    }
    values["focus_per_task"] = values["focus_hours"] / values["tasks_planned"]
    values["interruption_rate"] = values["interruptions"] / values["tasks_planned"]
    values["overdue_ratio"] = values["overdue_tasks"] / values["tasks_planned"]
    values["planned_load_hours"] = values["estimated_minutes"] / 60.0
    return pd.DataFrame([values], columns=FEATURES)


@lru_cache(maxsize=1)
def train_models() -> dict:
    """Train reproducible models and evaluate on held-out rows."""
    frame = build_productivity_dataset()
    features = frame[FEATURES]
    classification_target = frame["completion_likely"]
    regression_target = frame["actual_completion_minutes"]
    train_idx, test_idx = train_test_split(
        np.arange(len(frame)),
        test_size=0.2,
        random_state=42,
        stratify=classification_target,
    )
    x_train, x_test = features.iloc[train_idx], features.iloc[test_idx]
    y_class_train = classification_target.iloc[train_idx]\n    y_class_test = classification_target.iloc[test_idx]
    y_reg_train, y_reg_test = regression_target.iloc[train_idx], regression_target.iloc[test_idx]

    classifier = RandomForestClassifier(
        n_estimators=160, max_depth=8, min_samples_leaf=3,
        class_weight="balanced", random_state=42, n_jobs=-1,
    )
    regressor = RandomForestRegressor(
        n_estimators=160, max_depth=10, min_samples_leaf=3,
        random_state=42, n_jobs=-1,
    )
    classifier.fit(x_train, y_class_train)
    regressor.fit(x_train, y_reg_train)

    probabilities = classifier.predict_proba(x_test)[:, 1]
    class_predictions = classifier.predict(x_test)
    regression_predictions = regressor.predict(x_test)

    scaler = StandardScaler()
    scaled_train = scaler.fit_transform(x_train)
    scaled_test = scaler.transform(x_test)
    clusterer = KMeans(n_clusters=4, n_init=10, random_state=42)
    clusterer.fit(scaled_train)
    test_clusters = clusterer.predict(scaled_test)
    silhouette = silhouette_score(scaled_test, test_clusters)

    metrics = {
        "datasetRows": int(len(frame)),
        "trainRows": int(len(train_idx)),
        "testRows": int(len(test_idx)),
        "classification": {
            "accuracy": round(float(accuracy_score(y_class_test, class_predictions)), 4),
            "f1": round(float(f1_score(y_class_test, class_predictions, zero_division=0)), 4),
            "rocAuc": round(float(roc_auc_score(y_class_test, probabilities)), 4),
            "positiveRate": round(float(classification_target.mean()), 4),
        },
        "regression": {
            "maeMinutes": round(float(mean_absolute_error(y_reg_test, regression_predictions)), 2),
            "rmseMinutes": round(\n                float(np.sqrt(mean_squared_error(y_reg_test, regression_predictions))), 2\n            ),
            "r2": round(float(r2_score(y_reg_test, regression_predictions)), 4),
        },
        "clustering": {"clusters": 4, "silhouette": round(float(silhouette), 4)},
        "validation": (\n            "Deterministic synthetic data; stratified 80/20 held-out evaluation. "\n            "Not real-user evidence."\n        ),
    }
    return {
        "data": frame,
        "classifier": classifier,
        "regressor": regressor,
        "clusterer": clusterer,
        "scaler": scaler,
        "metrics": metrics,
    }


def predict_productivity(payload: ProductivityFeatures) -> dict:
    models = train_models()
    features = _feature_row(payload)
    probability = float(models["classifier"].predict_proba(features)[0, 1])
    duration = float(models["regressor"].predict(features)[0])
    cluster = int(models["clusterer"].predict(models["scaler"].transform(features))[0])
    return {
        "completionLikely": probability >= 0.5,
        "completionProbability": round(probability, 4),
        "predictedActualMinutes": round(max(0.0, duration), 1),
        "cluster": cluster,
        "modelVersion": MODEL_VERSION,
        "disclaimer": "Experimental estimate from synthetic data; not calibrated to an individual.",
    }


def explain_productivity(payload: ProductivityFeatures) -> dict:
    models = train_models()
    features = _feature_row(payload)
    explanation = shap.TreeExplainer(models["regressor"])
    raw_values = np.asarray(explanation.shap_values(features))
    values = raw_values.reshape(-1)
    base_values = np.asarray(explanation.expected_value).reshape(-1)
    impacts = [
        {
            "feature": name,
            "impactMinutes": round(float(value), 3),
            "inputValue": round(float(features.iloc[0][name]), 4),
        }
        for name, value in zip(FEATURES, values, strict=True)
    ]
    impacts.sort(key=lambda item: abs(item["impactMinutes"]), reverse=True)
    return {
        "prediction": predict_productivity(payload),
        "baseMinutes": round(float(base_values[0]), 3),
        "shapValues": impacts,
        "explanation": (\n            "Positive SHAP values increase predicted duration; negative values reduce it."\n        ),
    }


def dataset_summary() -> dict:
    frame = build_productivity_dataset()
    return {
        "rows": len(frame),
        "columns": list(frame.columns),
        "synthetic": True,
        "seed": 42,
        "targetRates": {"completionLikely": round(float(frame.completion_likely.mean()), 4)},
        "note": "Generated reproducibly for model development; contains no real user task history.",
    }


def model_metrics() -> dict:
    return {"modelVersion": MODEL_VERSION, **train_models()["metrics"]}


def cluster_profiles() -> dict:
    models = train_models()
    frame = models["data"].copy()
    scaled = models["scaler"].transform(frame[FEATURES])
    frame["cluster"] = models["clusterer"].predict(scaled)
    profiles = (
        frame.groupby("cluster")
        .agg(
            tasksPlanned=("tasks_planned", "mean"),
            focusHours=("focus_hours", "mean"),
            interruptions=("interruptions", "mean"),
            completionRate=("completion_rate", "mean"),
            overdueTasks=("overdue_tasks", "mean"),
        )
        .round(2)
        .reset_index()
    )
    return {
        "profiles": profiles.to_dict(orient="records"),
        "note": "Exploratory clusters from synthetic samples, not actual user segments.",
    }
