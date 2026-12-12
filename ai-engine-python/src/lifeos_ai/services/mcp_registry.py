"""Allowlisted, read-only MCP discovery and invocation over Streamable HTTP."""
import json
import re
from typing import Any

from pydantic import BaseModel, Field, ValidationError, field_validator

from lifeos_ai.core.config import Settings


class MCPServerConfig(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    url: str = Field(min_length=8, max_length=500)
    allowed_tools: list[str] = Field(default_factory=list, max_length=30)
    read_only_tools: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("name")
    @classmethod
    def safe_name(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
            raise ValueError("MCP server names may contain only letters, numbers, underscores and hyphens.")
        return value

    @field_validator("url")
    @classmethod
    def safe_url(cls, value: str) -> str:
        if not value.startswith(("http://", "https://")):
            raise ValueError("MCP servers must use HTTP or HTTPS Streamable HTTP transport.")
        return value

    @field_validator("read_only_tools")
    @classmethod
    def read_tools_are_allowlisted(cls, value, info):
        allowed = info.data.get("allowed_tools", [])
        if any(tool not in allowed for tool in value):
            raise ValueError("Every read-only MCP tool must also be explicitly allowlisted.")
        return value


class MCPRegistry:
    def __init__(self, settings: Settings):
        self.settings = settings

    def configured_servers(self) -> list[MCPServerConfig]:
        try:
            raw = json.loads(self.settings.mcp_servers_json or "[]")
            if not isinstance(raw, list):
                return []
            return [MCPServerConfig.model_validate(item) for item in raw]
        except (ValueError, TypeError, ValidationError):
            return []

    async def discover(self) -> list[dict[str, Any]]:
        from mcp import Client

        discovered: list[dict[str, Any]] = []
        for server in self.configured_servers():
            try:
                async with Client(server.url) as client:
                    response = await client.list_tools()
                for tool in response.tools:
                    if tool.name not in server.allowed_tools or tool.name not in server.read_only_tools:
                        continue
                    schema = getattr(tool, "input_schema", None) or getattr(tool, "inputSchema", None) or {
                        "type": "object", "properties": {}
                    }
                    discovered.append({
                        "server": server.name,
                        "server_url": server.url,
                        "tool": tool.name,
                        "description": str(tool.description or "")[:1000],
                        "input_schema": schema,
                    })
            except Exception:
                # An unavailable optional MCP server does not break local agents.
                continue
        return discovered

    async def call_read_only(self, server_name: str, tool_name: str, arguments: dict) -> dict:
        from mcp import Client

        server = next((item for item in self.configured_servers() if item.name == server_name), None)
        if server is None or tool_name not in server.allowed_tools or tool_name not in server.read_only_tools:
            raise PermissionError("MCP tool is not explicitly allowlisted as read-only.")
        async with Client(server.url) as client:
            result = await client.call_tool(tool_name, arguments)
        structured = getattr(result, "structured_content", None)
        if structured is not None:
            return {"server": server_name, "tool": tool_name, "result": structured}
        blocks = getattr(result, "content", []) or []
        texts = [getattr(block, "text", "") for block in blocks if getattr(block, "text", None)]
        return {"server": server_name, "tool": tool_name, "result": "\n".join(texts)[:12000]}
