"""Testes M9 — MCP Provider Adapters."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_token_counter_estimate():
    tokens = core.TokenCounter.estimate_tokens("Hello world")
    assert tokens > 0


def test_token_counter_cost():
    cost = core.TokenCounter.compute_cost(1000, 500, 0.01, 0.02)
    assert abs(cost - 0.02) < 1e-6


def test_rate_limiter_allow():
    limiter = core.RateLimiter(10.0)
    assert limiter.allow_request("openai") is True


def test_rate_limiter_block():
    limiter = core.RateLimiter(2.0)
    assert limiter.allow_request("openai") is True
    assert limiter.allow_request("openai") is True
    assert limiter.allow_request("openai") is False


def test_smart_router_one_provider():
    router = core.SmartRouter()
    assert router.provider_count == 0
