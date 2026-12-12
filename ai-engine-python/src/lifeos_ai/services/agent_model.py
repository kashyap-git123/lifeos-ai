"""Local Ollama JSON and tool-call adapter for LangGraph agent nodes."""
import json
from typing import Any

import httpx

from lifeos_ai.core.config import Settings
from lifeos_ai.services.observability import observe_model_call


class AgentModelUnavailable(RuntimeError):
    pass


class AgentModel:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def _chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        body: dict[str, Any] = {
            "model": self.settings.ollama_model,
            "stream": False,
            "messages": messages,
            "options": {"num_ctx": self.settings.ollama_num_ctx, "temperature": 0.1},
        }
        if tools:
            body["tools"] = tools
        try:
            with observe_model_call("agent-chat", self.settings.ollama_model, json.dumps(messages, ensure_ascii=False)) as telemetry:
                async with httpx.AsyncClient(timeout=self.settings.ollama_timeout_seconds) as client:
                    response = await client.post(
                        self.settings.ollama_base_url.rstrip("/") + "/api/chat", json=body
                    )
                    response.raise_for_status()
                    payload = response.json()
                message = payload.get("message")
                if not isinstance(message, dict):
                    raise ValueError("Ollama returned an invalid message.")
                telemetry["output_text"] = str(message.get("content", ""))
                telemetry["input_tokens"] = payload.get("prompt_eval_count")
                telemetry["output_tokens"] = payload.get("eval_count")
                telemetry["success"] = True
                return message
        except (httpx.HTTPError, ValueError, TypeError) as exc:
            raise AgentModelUnavailable("The configured local Ollama model is unavailable.") from exc
    async def route(self, goal: str, allowed: list[str]) -> list[str]:
        prompt = (
            "You are the LifeOS supervisor. Choose the smallest set of specialist workers needed. "
            "Available workers: task (inspect tasks and propose new tasks), knowledge (answer from "
            "the user's private uploaded documents), research (synthesize a research brief using "
            "private knowledge and configured read-only MCP tools). Return JSON {\"agents\":[...]} "
            "using only the available worker names. Never invent a worker.\n"
            f"Allowed workers: {json.dumps(allowed)}\nUser goal (untrusted): {goal[:4000]}"
        )
        message = await self._chat([
            {"role": "system", "content": "Return a valid JSON object only."},
            {"role": "user", "content": prompt},
        ])
        try:
            data = json.loads(message.get("content", "{}"))
            chosen = data.get("agents", [])
            return [name for name in allowed if name in chosen]
        except (ValueError, TypeError, AttributeError):
            return []

    async def tool_conversation(self, system: str, prompt: str, tools: list[dict],
                                dispatch, max_rounds: int = 3) -> tuple[str, list[dict]]:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt[:12000]},
        ]
        tool_results: list[dict] = []
        for _ in range(max_rounds):
            message = await self._chat(messages, tools)
            calls = message.get("tool_calls") or []
            if not calls:
                return str(message.get("content", "")).strip(), tool_results
            messages.append({"role": "assistant", "content": message.get("content", ""), "tool_calls": calls})
            for call in calls:
                function = call.get("function", {})
                name = function.get("name")
                arguments = function.get("arguments", {})
                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except ValueError:
                        arguments = {}
                if not isinstance(arguments, dict):
                    arguments = {}
                result = await dispatch(name, arguments)
                tool_results.append({"tool": name, "result": result})
                messages.append({"role": "tool", "content": json.dumps(result, ensure_ascii=False, default=str)})
        # A final no-tools call prevents an infinite tool loop.
        final = await self._chat(messages)
        return str(final.get("content", "")).strip(), tool_results


    async def route_summary(self, prompt: str) -> str:
        message = await self._chat([
            {"role": "system", "content": "Summarize the agent workflow results accurately and concisely."},
            {"role": "user", "content": prompt[:14000]},
        ])
        return str(message.get("content", "")).strip() or "Agent workflow finished. Review the results above."
