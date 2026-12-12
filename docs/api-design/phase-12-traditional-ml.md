# Phase 12 — Traditional Machine Learning

## Architecture

The browser calls authenticated Spring Boot endpoints under `/api/v1/ml`. Spring Boot forwards requests to the internal FastAPI service using the shared `X-Internal-Service-Token`. Python never accepts browser traffic directly. The ML feature is a synthetic-data demonstration and does not query personal task history.

## Dataset and preprocessing

The seeded generator creates 1,400 synthetic daily observations. Predictors include planned tasks, focus hours, interruptions, overdue tasks, estimated minutes and previous completion rate. Targets are completion-likelihood classification and actual completion duration.

Pandas removes duplicate rows, replaces infinite values with missing values, imputes numeric missing values using medians, clips planned tasks to at least one and derives:
- focus per task;
- interruptions per task;
- overdue tasks per planned task;
- estimated workload in hours.

The same stratified 80/20 row split is used for classifier and regressor. The scaler and KMeans model are fitted on training rows only.

## Models and metrics

- Classification: `RandomForestClassifier`; accuracy, F1 and ROC-AUC.
- Regression: `RandomForestRegressor`; MAE, RMSE and R².
- Clustering: `StandardScaler` + four-cluster `KMeans`; silhouette on held-out scaled rows.
- Explainability: SHAP `TreeExplainer` local impacts for the duration regressor.

Model training is cached in-process after the first request. Restarting the Python service clears the cache and retrains from the deterministic generator.

## Internal FastAPI endpoints

All routes require `X-Internal-Service-Token`:
- `GET /internal/v1/ml/dataset`
- `GET /internal/v1/ml/metrics`
- `POST /internal/v1/ml/predict`
- `POST /internal/v1/ml/explain`
- `GET /internal/v1/ml/clusters`

## Authenticated Java endpoints

- `GET /api/v1/ml/dataset`
- `GET /api/v1/ml/metrics`
- `POST /api/v1/ml/predict`
- `POST /api/v1/ml/explain`
- `GET /api/v1/ml/clusters`

### Prediction request

```json
{
  "tasksPlanned": 6,
  "focusHours": 4.5,
  "interruptions": 2,
  "overdueTasks": 1,
  "estimatedMinutes": 240,
  "previousCompletionRate": 0.8
}
```

## Interpretation

Completion probability is the classifier's estimated probability that at least 70% of planned tasks are completed. Predicted duration is the regressor's estimate of actual completion minutes. Cluster labels are arbitrary and exploratory. Positive SHAP values increase predicted duration relative to the model's baseline; negative values reduce it.

The synthetic training distribution is not a population sample. Do not interpret its scores as evidence of real-world predictive quality or as an individualized productivity assessment.
