def test_ml_routes_require_internal_token(client):
    assert client.get("/internal/v1/ml/dataset").status_code == 401


def test_ml_dataset_and_metrics(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    dataset = client.get("/internal/v1/ml/dataset", headers=headers)
    assert dataset.status_code == 200
    assert dataset.json()["synthetic"] is True
    metrics = client.get("/internal/v1/ml/metrics", headers=headers)
    assert metrics.status_code == 200
    assert metrics.json()["datasetRows"] >= 1000


def test_ml_prediction_contract(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    payload = {
        "tasksPlanned": 6,
        "focusHours": 4.5,
        "interruptions": 2,
        "overdueTasks": 1,
        "estimatedMinutes": 240,
        "previousCompletionRate": 0.8,
    }
    response = client.post("/internal/v1/ml/predict", json=payload, headers=headers)
    assert response.status_code == 200
    assert 0 <= response.json()["completionProbability"] <= 1
    assert response.json()["predictedActualMinutes"] > 0
