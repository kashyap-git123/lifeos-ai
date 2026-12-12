def test_memory_routes_require_internal_token(client):
    assert client.get("/internal/v1/memory/conversations?user_id=1").status_code == 401
    assert client.get("/internal/v1/memory/memories?user_id=1").status_code == 401


def test_memory_routes_are_registered(client):
    from lifeos_ai.main import app
    paths = {route.path for route in app.routes}
    assert "/internal/v1/memory/conversations" in paths
    assert "/internal/v1/memory/conversations/{conversation_id}/messages" in paths
    assert "/internal/v1/memory/memories/{memory_id}" in paths
    assert "/internal/v1/memory/memories/search" in paths


def test_memory_schema_rejects_invalid_type():
    import pytest
    from pydantic import ValidationError
    from lifeos_ai.schemas.memory import MemoryCreateRequest
    with pytest.raises(ValidationError):
        MemoryCreateRequest(content="A saved fact", memory_type="INVALID")
