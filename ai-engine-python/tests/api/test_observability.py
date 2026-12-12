def test_observability_endpoints_require_internal_token(client):
    assert client.get("/internal/v1/observability/summary").status_code == 401
    assert client.get("/internal/v1/observability/providers").status_code == 401


def test_observability_summary_and_evaluation_are_available_to_internal_service(client):
    headers = {"X-Internal-Service-Token": "test-internal-token"}
    summary = client.get("/internal/v1/observability/summary", headers=headers)
    assert summary.status_code == 200
    assert "model_latency_ms" in summary.json()
    assert "retrieval_call_count" in summary.json()

    report = client.post("/internal/v1/observability/evaluate", headers=headers, json={
        "k": 5,
        "cases": [{
            "query": "Where is the auth rule documented?",
            "expected_document_ids": ["auth"],
            "retrieved_document_ids": ["auth"],
            "expected_citation_ids": ["auth"],
            "cited_document_ids": ["auth"],
            "answer_supported": True,
            "agent_workflow_passed": True,
        }],
    })
    assert report.status_code == 200
    assert report.json()["metrics"]["recall_at_k"] == 1.0
    assert report.json()["metrics"]["agent_workflow_passed"] == 1.0


def test_optional_evaluator_provider_status_is_safe(client):
    response = client.get(
        "/internal/v1/observability/providers",
        headers={"X-Internal-Service-Token": "test-internal-token"},
    )
    assert response.status_code == 200
    assert set(response.json()) == {"ragas", "deepeval", "langfuse"}
