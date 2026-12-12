def test_multimodal_routes_require_internal_token(client):
    response = client.post(
        "/internal/v1/multimodal/speech-to-text",
        json={"filename": "sample.wav", "contentType": "audio/wav", "contentBase64": "dGVzdA=="},
    )
    assert response.status_code == 401


def test_evaluation_dashboard_is_protected(client):
    assert client.get("/internal/v1/evaluation/dashboard").status_code == 401


def test_evaluation_dashboard_returns_golden_metrics(client):
    response = client.get(
        "/internal/v1/evaluation/dashboard",
        headers={"X-Internal-Service-Token": "test-internal-token"},
    )
    assert response.status_code == 200
    assert response.json()["evaluation"]["caseCount"] >= 5
