def test_ml_routes_require_internal_service_token(client):
    assert client.get("/internal/v1/ml/dataset").status_code == 401


def test_ml_dataset_and_metrics_are_protected_and_document_synthetic_source(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    dataset = client.get("/internal/v1/ml/dataset", headers=headers)
    assert dataset.status_code == 200
    assert dataset.json()["synthetic"] is True
    metrics = client.get("/internal/v1/ml/metrics", headers=headers)
    assert metrics.status_code == 200
    assert metrics.json()["datasetRows"] == 1400
    assert metrics.json()["trainRows"] == 1120
    assert metrics.json()["testRows"] == 280


def test_prediction_and_explanation_api_contract(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    payload = {
        "tasksPlanned": 6,
        "focusHours": 4.5,
        "interruptions": 2,
        "overdueTasks": 1,
        "estimatedMinutes": 240,
        "previousCompletionRate": 0.8,
    }
    prediction = client.post("/internal/v1/ml/predict", json=payload, headers=headers)
    assert prediction.status_code == 200
    assert 0 <= prediction.json()["completionProbability"] <= 1
    explanation = client.post("/internal/v1/ml/explain", json=payload, headers=headers)
    assert explanation.status_code == 200
    assert len(explanation.json()["shapValues"]) == 10


def test_prediction_rejects_out_of_distribution_and_unknown_fields(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    invalid = {
        "tasksPlanned": 25, "focusHours": 20, "interruptions": 80,
        "overdueTasks": 50, "estimatedMinutes": 3000,
        "previousCompletionRate": 1.5,
    }
    assert client.post("/internal/v1/ml/predict", json=invalid, headers=headers).status_code == 422
    valid = {
        "tasksPlanned": 6, "focusHours": 4.5, "interruptions": 2,
        "overdueTasks": 1, "estimatedMinutes": 240, "previousCompletionRate": 0.8,
        "userId": 999,
    }
    assert client.post("/internal/v1/ml/predict", json=valid, headers=headers).status_code == 422


def test_cluster_profiles_api(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    response = client.get("/internal/v1/ml/clusters", headers=headers)
    assert response.status_code == 200
    assert len(response.json()["profiles"]) == 4
