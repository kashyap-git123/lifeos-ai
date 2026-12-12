import pytest
from fastapi.testclient import TestClient

from lifeos_ai.core.config import get_settings
from lifeos_ai.main import create_app


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("LIFEOS_INTERNAL_API_TOKEN", "test-internal-token")
    monkeypatch.setenv("LIFEOS_ENVIRONMENT", "test")
    get_settings.cache_clear()
    with TestClient(create_app()) as c:
        yield c
    get_settings.cache_clear()
