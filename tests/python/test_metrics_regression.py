"""Regressão do Metrics Module (M2)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_regression_faithfulness_deterministic():
    calc = core.FaithfulnessCalculator()
    ctx = ["lisboa é a capital de portugal desde 1255"]
    resp = "lisboa capital portugal"
    a = calc.compute(resp, ctx)
    b = calc.compute(resp, ctx)
    assert a == b
    assert a > 0.5


def test_regression_relevancy_deterministic():
    calc = core.AnswerRelevancyCalculator()
    a = calc.compute("capital de portugal", "lisboa")
    b = calc.compute("capital de portugal", "lisboa")
    assert a == b


def test_regression_cost_consistency():
    calc = core.CostCalculator()
    model = core.CostModel()
    model.provider = "test"
    model.input_price_per_1k_tokens = 0.01
    model.output_price_per_1k_tokens = 0.02
    calc.register_model(model)

    tokens = core.TokenCount()
    tokens.input_tokens = 1000
    tokens.output_tokens = 1000
    a = calc.compute("test", tokens)
    b = calc.compute("test", tokens)
    assert a == b
    assert abs(a - 0.03) < 1e-6


def test_regression_toxicity_stub_stable():
    scorer = core.ToxicityScorer()
    for _ in range(10):
        r = scorer.score("texto qualquer")
        assert r.is_safe is True
        assert r.score == 0.0


def test_regression_percentile_monotonic():
    values = list(range(1, 101))
    p50 = core.percentile(values, 50)
    p95 = core.percentile(values, 95)
    p99 = core.percentile(values, 99)
    assert p50 <= p95 <= p99
