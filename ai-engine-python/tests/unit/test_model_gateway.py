import asyncio
import json

import httpx
import pytest

from lifeos_ai.core.config import Settings
from lifeos_ai.services.model_gateway import ModelOutputError, ModelUnavailable, OllamaGateway


def test_gateway_posts_json_mode_and_returns_model_metadata(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"model": "qwen2.5:3b", "message": {"content": '{"tasks": []}'}}

    class FakeClient:
        def __init__(self, timeout):
            captured["timeout"] = timeout

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def post(self, url, json):
            captured["url"] = url
            captured["body"] = json
            return FakeResponse()

    monkeypatch.setattr("lifeos_ai.services.model_gateway.httpx.AsyncClient", FakeClient)
    settings = Settings(ollama_base_url="http://localhost:11434/", ollama_timeout_seconds=12)
    result = asyncio.run(OllamaGateway(settings).generate_planner_json({"text": "Plan my day"}))

    assert result.model == "qwen2.5:3b"
    assert result.provider == "ollama"
    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["timeout"] == 12
    assert captured["body"]["format"] == "json"
    assert captured["body"]["stream"] is False
    assert json.loads(result.content) == {"tasks": []}


def test_gateway_rejects_prompt_over_context_budget():
    settings = Settings(ollama_num_ctx=1)
    with pytest.raises(ModelOutputError, match="context budget"):
        asyncio.run(OllamaGateway(settings).generate_planner_json({"text": "A long enough prompt"}))


def test_gateway_reports_connection_failure(monkeypatch):
    class FailingClient:
        def __init__(self, timeout):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def post(self, *_args, **_kwargs):
            raise httpx.ConnectError("offline")

    monkeypatch.setattr("lifeos_ai.services.model_gateway.httpx.AsyncClient", FailingClient)
    with pytest.raises(ModelUnavailable, match="Local Ollama is unavailable"):
        asyncio.run(OllamaGateway(Settings()).generate_planner_json({"text": "Plan my day"}))
