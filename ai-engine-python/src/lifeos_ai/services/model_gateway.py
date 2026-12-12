"""Provider boundary for local Ollama chat-completions with JSON mode."""

import json
import time
from dataclasses import dataclass

import httpx

from lifeos_ai.core.config import Settings
from lifeos_ai.services.observability import record_model
from lifeos_ai.services.prompt_templates import PLANNER_SYSTEM_PROMPT, planner_prompt


@dataclass
class ModelResult:
    content: str
    model: str
    provider: str
    prompt_tokens_estimate: int


class ModelUnavailable(RuntimeError):
    pass


class ModelOutputError(RuntimeError):
    pass


class OllamaGateway:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def generate_planner_json(self, payload: dict) -> ModelResult:
        prompt = planner_prompt(payload)
        estimate = max(1, (len(PLANNER_SYSTEM_PROMPT) + len(prompt) + 3) // 4)
        if estimate > self.settings.ollama_num_ctx:
            raise ModelOutputError("Planner input exceeds configured context budget.")
        body = {
            "model": self.settings.ollama_model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "options": {"num_ctx": self.settings.ollama_num_ctx, "temperature": 0.1},
        }
        started = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=self.settings.ollama_timeout_seconds) as client:
                response = await client.post(
                    self.settings.ollama_base_url.rstrip("/") + "/api/chat", json=body
                )
                response.raise_for_status()
                data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ModelUnavailable(
                "Local Ollama is unavailable. Start Ollama and pull the configured model."
            ) from exc
        finally:
            elapsed = (time.perf_counter() - started) * 1000
        content = data.get("message", {}).get("content") if "data" in locals() else None
        record_model(
            "ollama",
            self.settings.ollama_model,
            elapsed,
            int(data.get("prompt_eval_count", estimate) or estimate)
            if "data" in locals()
            else estimate,
            int(data.get("eval_count", 0) or 0) if "data" in locals() else 0,
        )
        if not isinstance(content, str) or not content.strip():
            raise ModelOutputError("Ollama returned an empty response.")
        return ModelResult(
            content, str(data.get("model", self.settings.ollama_model)), "ollama", estimate
        )


def chat_json(prompt: str, system: str = "Return valid JSON only.") -> dict:
    """Synchronous local JSON-mode call used by RAG and meeting summarization."""
    from lifeos_ai.core.config import get_settings

    settings = get_settings()
    started = time.perf_counter()
    data = {}
    try:
        response = httpx.post(
            settings.ollama_base_url.rstrip("/") + "/api/chat",
            json={
                "model": settings.ollama_model,
                "stream": False,
                "format": "json",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                "options": {"num_ctx": settings.ollama_num_ctx, "temperature": 0.1},
            },
            timeout=settings.ollama_timeout_seconds,
        )
        response.raise_for_status()
        data = response.json()
        payload = json.loads(data.get("message", {}).get("content", ""))
        if not isinstance(payload, dict):
            raise ValueError("Expected JSON object")
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        raise ModelUnavailable("Local Ollama JSON generation is unavailable.") from exc
    finally:
        elapsed = (time.perf_counter() - started) * 1000
        record_model(
            "ollama",
            settings.ollama_model,
            elapsed,
            int(data.get("prompt_eval_count", max(1, len(prompt) // 4)) or 0),
            int(data.get("eval_count", 0) or 0),
        )
    return payload
