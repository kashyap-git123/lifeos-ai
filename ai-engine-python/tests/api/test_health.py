def test_liveness_is_available(client):
    r = client.get("/health/live")
    assert r.status_code == 200 and r.json()["status"] == "UP"


def test_readiness_is_up_when_internal_auth_is_configured(client):
    r = client.get("/health/ready")
    assert r.status_code == 200 and r.json()["checks"] == {
        "internalAuthentication": "UP",
        "interpreter": "UP",
    }


def test_readiness_returns_503_without_internal_token(monkeypatch):
    from fastapi.testclient import TestClient

    from lifeos_ai.core.config import get_settings
    from lifeos_ai.main import create_app

    monkeypatch.setenv("LIFEOS_INTERNAL_API_TOKEN", "")
    get_settings.cache_clear()
    with TestClient(create_app()) as c:
        r = c.get("/health/ready")
    assert r.status_code == 503
    get_settings.cache_clear()
