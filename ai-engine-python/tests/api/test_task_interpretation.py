def payload():
    return {
        "userContext": {"userId": 101},
        "text": "Finish my Spring Boot assignment by 2027-01-15 and make it high priority",
    }


def test_internal_endpoint_requires_service_token(client):
    assert client.post("/internal/v1/tasks/interpret", json=payload()).status_code == 401


def test_internal_endpoint_accepts_valid_token_and_returns_contract(client):
    r = client.post(
        "/internal/v1/tasks/interpret",
        json=payload(),
        headers={"X-Internal-Service-Token": "test-internal-token"},
    )
    assert r.status_code == 200
    b = r.json()
    assert (
        b["requiresConfirmation"] is True
        and b["suggestions"][0]["priority"] == "HIGH"
        and b["suggestions"][0]["dueAt"] == "2027-01-15T23:59:00Z"
    )


def test_invalid_user_context_is_rejected(client):
    assert (
        client.post(
            "/internal/v1/tasks/interpret",
            json={"userContext": {"userId": 0}, "text": "Do something"},
            headers={"X-Internal-Service-Token": "test-internal-token"},
        ).status_code
        == 422
    )


def test_unexpected_fields_are_rejected(client):
    assert (
        client.post(
            "/internal/v1/tasks/interpret",
            json=payload() | {"admin": True},
            headers={"X-Internal-Service-Token": "test-internal-token"},
        ).status_code
        == 422
    )


def test_internal_endpoint_rejects_wrong_token(client):
    assert (
        client.post(
            "/internal/v1/tasks/interpret",
            json=payload(),
            headers={"X-Internal-Service-Token": "wrong-token"},
        ).status_code
        == 401
    )
