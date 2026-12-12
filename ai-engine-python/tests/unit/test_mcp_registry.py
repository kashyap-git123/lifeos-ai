from lifeos_ai.core.config import Settings
from lifeos_ai.services.mcp_registry import MCPRegistry


def test_mcp_registry_ignores_invalid_configuration():
    registry = MCPRegistry(Settings(mcp_servers_json='{"not":"a list"}'))
    assert registry.configured_servers() == []


def test_mcp_registry_only_accepts_explicit_read_only_allowlist():
    settings = Settings(mcp_servers_json='[{"name":"docs","url":"http://127.0.0.1:9000/mcp","allowed_tools":["search","delete"],"read_only_tools":["search"]}]')
    servers = MCPRegistry(settings).configured_servers()
    assert len(servers) == 1
    assert servers[0].read_only_tools == ["search"]


def test_mcp_registry_rejects_read_tool_not_allowlisted():
    settings = Settings(mcp_servers_json='[{"name":"docs","url":"http://127.0.0.1:9000/mcp","allowed_tools":["search"],"read_only_tools":["delete"]}]')
    assert MCPRegistry(settings).configured_servers() == []
