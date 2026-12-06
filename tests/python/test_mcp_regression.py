"""Regressão do MCP Integration Layer (M3)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_regression_mcp_manager_deterministic():
    manager = core.MCPClientManager()
    config = core.MCPConfig()
    config.provider_name = "test"
    manager.register_provider(config)
    a = manager.total_connections()
    b = manager.total_connections()
    assert a == b == 1


def test_regression_mcp_connection_stable():
    manager = core.MCPClientManager()
    config = core.MCPConfig()
    config.provider_name = "test"
    manager.register_provider(config)
    conn = manager.get_connection("test")
    conn_id = conn.id
    manager.release_connection(conn_id)
    conn2 = manager.get_connection("test")
    assert conn2.id == conn_id  # mesma conexão reutilizada


def test_regression_mcp_fallback_stable():
    handler = core.FallbackHandler()
    provider = core.MockProvider("stable", 10.0)
    handler.add_provider(provider)
    msgs = [core.Message()]
    msgs[0].role = "user"
    msgs[0].content = "test"
    for _ in range(10):
        resp = handler.complete_with_fallback(msgs)
        assert resp.content == "stable"


def test_regression_mcp_mock_provider_consistent():
    provider = core.MockProvider("consistent", 20.0)
    msgs = [core.Message()]
    msgs[0].role = "user"
    msgs[0].content = "test"
    a = provider.complete(msgs)
    b = provider.complete(msgs)
    assert a.content == b.content
    assert a.latency_ms == b.latency_ms == 20.0
