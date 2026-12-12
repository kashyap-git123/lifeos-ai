"""Reproducible, synthetic productivity ML baseline. Never trains on private user content."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib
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
    rng = np.random.default_rng(seed)
    planned = rng.integers(2, 13, size=rows)
    focus = rng.uniform(0.5, 8.0, size=rows)
    interruptions = rng.poisson(4.0, size=rows).clip(0, 18)
    overdue = rng.poisson(1.3, size=rows).clip(0, 8)
    estimated = rng.integers(30, 481, size=rows)
    previous = rng.beta(5, 2, size=rows)
    logit = (
        -0.55
        + 0.28 * focus
        - 0.075 * interruptions
        - 0.19 * overdue
        + 1.05 * previous
        - 0.035 * planned
    )
    probability = 1 / (1 + np.exp(-logit))
    completed = rng.binomial(planned, probability)
    completion_rate = completed / planned
    actual = estimated * (
        1 + 0.035 * interruptions + 0.12 * overdue - 0.035 * focus - 0.12 * previous
    ) + rng.normal(0, 22, size=rows)
    df = pd.DataFrame(
        {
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
        }
    )
    return clean_and_engineer(df)


def clean_and_engineer(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy().drop_duplicates()
    numeric = cleaned.select_dtypes(include="number").columns
    cleaned[numeric] = cleaned[numeric].replace([np.inf, -np.inf], np.nan)
    cleaned[numeric] = cleaned[numeric].fillna(cleaned[numeric].median())
    cleaned["tasks_planned"] = cleaned["tasks_planned"].clip(lower=1)
    cleaned["focus_per_task"] = cleaned["focus_hours"] / cleaned["tasks_planned"]
    cleaned["interruption_rate"] = cleaned["interruptions"] / cleaned["tasks_planned"]
    cleaned["overdue_ratio"] = cleaned["overdue_tasks"] / cleaned["tasks_planned"]
    cleaned["planned_load_hours"] = cleaned["estimated_minutes"] / 60
    return cleaned


@lru_cache(maxsize=1)
def train_models() -> dict:
    df = build_productivity_dataset()
    x = df[FEATURES]
    y_class = df["completion_likely"]
    y_reg = df["actual_completion_minutes"]
    x_train, x_test, yc_train, yc_test = train_test_split(
        x, y_class, test_size=0.2, random_state=42, stratify=y_class
    )
    _, _, yr_train, yr_test = train_test_split(x, y_reg, test_size=0.2, random_state=42)
    classifier = RandomForestClassifier(
        n_estimators=180,
        max_depth=8,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    regressor = RandomForestRegressor(
        n_estimators=180, max_depth=10, min_samples_leaf=3, random_state=42, n_jobs=-1
    )
    classifier.fit(x_train, yc_train)
    regressor.fit(x_train, yr_train)
    probabilities = classifier.predict_proba(x_test)[:, 1]
    class_pred = classifier.predict(x_test)
    regression_pred = regressor.predict(x_test)
    scaler = StandardScaler()
    scaled = scaler.fit_transform(x)
    clusterer = KMeans(n_clusters=4, n_init=10, random_state=42)
    labels = clusterer.fit_predict(scaled)
    metrics = {
        "datasetRows": int(len(df)),
        "classification": {
            "accuracy": round(float(accuracy_score(yc_test, class_pred)), 4),
            "f1": round(float(f1_score(yc_test, class_pred, zero_division=0)), 4),
            "rocAuc": round(float(roc_auc_score(yc_test, probabilities)), 4),
            "positiveRate": round(float(y_class.mean()), 4),
        },
        "regression": {
            "maeMinutes": round(float(mean_absolute_error(yr_test, regression_pred)), 2),
            "rmseMinutes": round(float(np.sqrt(mean_squared_error(yr_test, regression_pred))), 2),
            "r2": round(float(r2_score(yr_test, regression_pred)), 4),
        },
        "clustering": {
            "clusters": 4,
            "silhouette": round(float(silhouette_score(scaled, labels)), 4),
        },
        "validation": "Synthetic held-out test split; not a benchmark of any real user's productivity.",
    }
    artifact_dir = Path("./data/ml-models")
    artifact_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": classifier, "features": FEATURES, "version": MODEL_VERSION},
        artifact_dir / "completion-classifier.joblib",
    )
    joblib.dump(
        {"model": regressor, "features": FEATURES, "version": MODEL_VERSION},
        artifact_dir / "duration-regressor.joblib",
    )
    joblib.dump(
        {"model": clusterer, "scaler": scaler, "features": FEATURES, "version": MODEL_VERSION},
        artifact_dir / "productivity-clusters.joblib",
    )
    return {
        "data": df,
        "classifier": classifier,
        "regressor": regressor,
        "clusterer": clusterer,
        "scaler": scaler,
        "metrics": metrics,
    }


def _feature_row(payload: ProductivityFeatures) -> pd.DataFrame:
    row = {
        "tasks_planned": payload.tasksPlanned,
        "focus_hours": payload.focusHours,
        "interruptions": payload.interruptions,
        "overdue_tasks": payload.overdueTasks,
        "estimated_minutes": payload.estimatedMinutes,
        "previous_completion_rate": payload.previousCompletionRate,
    }
    row["focus_per_task"] = row["focus_hours"] / max(1, row["tasks_planned"])
    row["interruption_rate"] = row["interruptions"] / max(1, row["tasks_planned"])
    row["overdue_ratio"] = row["overdue_tasks"] / max(1, row["tasks_planned"])
    row["planned_load_hours"] = row["estimated_minutes"] / 60
    return pd.DataFrame([row], columns=FEATURES)


def predict_productivity(payload: ProductivityFeatures) -> dict:
    models = train_models()
    x = _feature_row(payload)
    probability = float(models["classifier"].predict_proba(x)[0, 1])
    predicted = float(models["regressor"].predict(x)[0])
    cluster = int(models["clusterer"].predict(models["scaler"].transform(x))[0])
    return {
        "completionLikely": probability >= 0.5,
        "completionProbability": round(probability, 4),
        "predictedActualMinutes": round(max(0, predicted), 1),
        "cluster": cluster,
        "modelVersion": MODEL_VERSION,
    }


def explain_productivity(payload: ProductivityFeatures) -> dict:
    models = train_models()
    x = _feature_row(payload)
    prediction = predict_productivity(payload)
    try:
        explainer = shap.TreeExplainer(models["regressor"])
        values = np.asarray(explainer.shap_values(x)).reshape(-1)
        base = float(np.asarray(explainer.expected_value).reshape(-1)[0])
        impacts = [
            {
                "feature": name,
                "impactMinutes": round(float(value), 2),
                "value": round(float(x.iloc[0][name]), 3),
            }
            for name, value in zip(FEATURES, values, strict=True)
        ]
        impacts.sort(key=lambda item: abs(item["impactMinutes"]), reverse=True)
        return {
            "prediction": prediction,
            "baseMinutes": round(base, 2),
            "shapValues": impacts,
            "explanation": "Positive SHAP values increase predicted completion duration; negative values reduce it.",
        }
    except Exception:
        importances = models["regressor"].feature_importances_
        ranked = sorted(
            [
                {"feature": name, "importance": round(float(value), 4)}
                for name, value in zip(FEATURES, importances, strict=True)
            ],
            key=lambda item: item["importance"],
            reverse=True,
        )
        return {
            "prediction": prediction,
            "shapValues": [],
            "featureImportanceFallback": ranked,
            "explanation": "SHAP could not calculate for this runtime; global tree feature importance is shown instead.",
        }


def dataset_summary() -> dict:
    df = build_productivity_dataset()
    return {
        "rows": len(df),
        "columns": list(df.columns),
        "synthetic": True,
        "seed": 42,
        "targetRates": {"completionLikely": round(float(df.completion_likely.mean()), 4)},
        "note": "Generated reproducibly for model development; does not contain real user task history.",
    }


def model_metrics() -> dict:
    return {"modelVersion": MODEL_VERSION, **train_models()["metrics"]}


def cluster_profiles() -> dict:
    models = train_models()
    df = models["data"].copy()
    df["cluster"] = models["clusterer"].labels_
    profile = (
        df.groupby("cluster")
        .agg(
            usersimulated=("tasks_planned", "mean"),
            focusHours=("focus_hours", "mean"),
            interruptions=("interruptions", "mean"),
            completionRate=("completion_rate", "mean"),
            overdueTasks=("overdue_tasks", "mean"),
        )
        .round(2)
        .reset_index()
    )
    return {
        "profiles": profile.to_dict(orient="records"),
        "note": "Clusters are exploratory groups from synthetic samples, not user segments.",
    }
