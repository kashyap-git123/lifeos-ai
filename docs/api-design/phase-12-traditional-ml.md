# Phase 12 — Traditional Machine Learning

## Dataset and feature engineering
The service creates a deterministic synthetic productivity dataset (seed 42, 1,400 rows). Pandas removes duplicates, replaces infinities, fills numeric nulls with medians, clips invalid planned-task counts, and engineers focus-per-task, interruption-rate, overdue-ratio, and planned-load-hours features. Synthetic targets are completion-likelihood classification and actual-duration regression.

## Models
- Classification: RandomForestClassifier, evaluated on a stratified 80/20 holdout using accuracy, F1 and ROC-AUC.
- Regression: RandomForestRegressor, evaluated using MAE, RMSE and R².
- Clustering: StandardScaler + KMeans (four clusters), evaluated with silhouette score.
- Explanations: SHAP TreeExplainer on the regression forest. A global feature-importance fallback is returned if SHAP is unavailable in the runtime.
- Model artifacts are written to `./data/ml-models`; mount that path persistently if artifacts must survive container recreation. The service currently retrains the in-process model cache on startup/first use.

## API
Internal Python endpoints require the Java service token:
- `GET /internal/v1/ml/dataset`
- `GET /internal/v1/ml/metrics`
- `POST /internal/v1/ml/predict`
- `POST /internal/v1/ml/explain`
- `GET /internal/v1/ml/clusters`

Authenticated Java endpoints:
- `GET /api/v1/ml/dataset`
- `GET /api/v1/ml/metrics`
- `POST /api/v1/ml/predict`
- `POST /api/v1/ml/explain`
- `GET /api/v1/ml/clusters`

## Input contract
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

## Interpretation and limitations
This phase deliberately uses synthetic data to make the training/evaluation pipeline reproducible without uploading private user data or fabricating actual productivity history. Predictions are demonstrations only and are not calibrated for individual users. Cluster identifiers are arbitrary. Collect consented real data, define a representative target, check data quality and fairness, and re-evaluate before using predictions to make consequential recommendations.
