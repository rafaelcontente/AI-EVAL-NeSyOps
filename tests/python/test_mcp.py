"""Testes do MCP Integration Layer (M3) via bindings C++."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_mcp_client_manager_register():
    manager = core.MCPClientManager()
    config = core.MCPConfig()
    config.provider_name = "openai"
    config.endpoint = "https://api.openai.com"
    config.api_key = "test-key"
    manager.register_provider(config)
    assert manager.total_connections() == 1


def test_mcp_client_manager_get_connection():
    manager = core.MCPClientManager()
    config = core.MCPConfig()
    config.provider_name = "openai"
    manager.register_provider(config)
    conn = manager.get_connection("openai")
    assert conn is not None
    assert conn.status == core.ConnectionStatus.ACTIVE
    assert conn.active_requests == 1


def test_mcp_client_manager_release():
    manager = core.MCPClientManager()
    config = core.MCPConfig()
    config.provider_name = "openai"
    manager.register_provider(config)
    conn = manager.get_connection("openai")
    manager.release_connection(conn.id)
    assert conn.status == core.ConnectionStatus.IDLE
    assert conn.active_requests == 0


def test_mcp_mock_provider():
    provider = core.MockProvider("hello", 15.0)
    assert provider.name() == "mock"
    msgs = [core.Message()]
    msgs[0].role = "user"
    msgs[0].content = "hi"
    resp = provider.complete(msgs)
    assert resp.content == "hello"
    assert resp.latency_ms == 15.0


def test_mcp_fallback_handler():
    handler = core.FallbackHandler()
    provider = core.MockProvider("ok", 10.0)
    handler.add_provider(provider)
    msgs = [core.Message()]
    msgs[0].role = "user"
    msgs[0].content = "test"
    resp = handler.complete_with_fallback(msgs)
    assert resp.content == "ok"
    assert handler.provider_count() == 1
