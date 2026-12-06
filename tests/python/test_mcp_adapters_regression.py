"""Regressão M9 — MCP Provider Adapters."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_regression_token_counter_deterministic():
    a = core.TokenCounter.estimate_tokens("test")
    b = core.TokenCounter.estimate_tokens("test")
    assert a == b


def test_regression_rate_limiter_reset():
    limiter = core.RateLimiter(2.0)
    limiter.allow_request("openai")
    limiter.allow_request("openai")
    limiter.reset()
    assert limiter.requests_in_window("openai") == 0
    assert limiter.allow_request("openai") is True


def test_regression_smart_router_stable():
    router = core.SmartRouter()
    assert router.provider_count == 0
    assert router.provider_count == 0
