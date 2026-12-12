def test_memory_routes_require_internal_token(client):
    response = client.get("/internal/v1/memory/conversations?user_id=1")
    assert response.status_code == 401


def test_create_conversation_uses_trusted_user_context(client):
    from unittest.mock import patch

    with patch(
        "lifeos_ai.api.routes.memory.create_conversation", return_value={"id": 3, "title": "Test"}
    ) as mocked:
        response = client.post(
            "/internal/v1/memory/conversations",
            headers={"X-Internal-Service-Token": "test-internal-token"},
            json={"userContext": {"userId": 77}, "title": "Test"},
        )
    assert response.status_code == 200
    mocked.assert_called_once_with(77, "Test")


def test_memory_update_uses_trusted_user_context(client):
    from unittest.mock import patch

    with patch("lifeos_ai.api.routes.memory.update_memory", return_value={"id": 9}) as mocked:
        response = client.post(
            "/internal/v1/memory/memories/9/update",
            headers={"X-Internal-Service-Token": "test-internal-token"},
            json={
                "userContext": {"userId": 88},
                "content": "Prefers concise summaries",
                "memoryType": "SEMANTIC",
                "confidence": 0.8,
            },
        )
    assert response.status_code == 200
    mocked.assert_called_once_with(88, 9, "Prefers concise summaries", "SEMANTIC", None, 0.8)
