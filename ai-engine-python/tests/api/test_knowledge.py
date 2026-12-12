from unittest.mock import patch


def test_knowledge_routes_require_internal_token(client):
    response = client.post(
        "/internal/v1/knowledge/search",
        json={"userContext": {"userId": 1}, "query": "architecture"},
    )
    assert response.status_code == 401


def test_knowledge_search_is_scoped_and_returns_results(client):
    with patch(
        "lifeos_ai.api.routes.knowledge.retrieve",
        return_value=[{"chunkId": 7, "content": "private"}],
    ) as mocked:
        response = client.post(
            "/internal/v1/knowledge/search",
            headers={"X-Internal-Service-Token": "test-internal-token"},
            json={"userContext": {"userId": 42}, "query": "private notes"},
        )
    assert response.status_code == 200
    mocked.assert_called_once_with(42, "private notes", 6)


def test_upload_rejects_invalid_base64(client):
    response = client.post(
        "/internal/v1/knowledge/documents",
        headers={"X-Internal-Service-Token": "test-internal-token"},
        json={
            "userContext": {"userId": 42},
            "filename": "a.txt",
            "contentType": "text/plain",
            "contentBase64": "%%%!",
        },
    )
    assert response.status_code == 422
