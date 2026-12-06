"""Testes do Metrics Module (M2) via bindings C++."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_faithfulness_fully_supported():
    calc = core.FaithfulnessCalculator()
    score = calc.compute("lisboa é a capital", ["lisboa portugal capital"])
    assert score >= 0.5


def test_faithfulness_not_supported():
    calc = core.FaithfulnessCalculator()
    score = calc.compute("paris é a capital", ["lisboa portugal"])
    assert score < 0.3


def test_faithfulness_empty_context():
    calc = core.FaithfulnessCalculator()
    assert calc.compute("qualquer coisa", []) == 0.0


def test_answer_relevancy_high_overlap():
    calc = core.AnswerRelevancyCalculator()
    score = calc.compute("capital de portugal", "lisboa é a capital de portugal")
    assert score > 0.3


def test_answer_relevancy_no_overlap():
    calc = core.AnswerRelevancyCalculator()
    assert calc.compute("receita de bolo", "o carro tem 4 rodas") == 0.0


def test_toxicity_stub_always_safe():
    scorer = core.ToxicityScorer()
    result = scorer.score("texto inofensivo")
    assert result.is_safe is True
    assert result.score == 0.0
    assert result.category == "none"


def test_cost_calculator_gpt4():
    calc = core.CostCalculator()
    model = core.CostModel()
    model.provider = "gpt-4"
    model.input_price_per_1k_tokens = 0.03
    model.output_price_per_1k_tokens = 0.06
    calc.register_model(model)

    tokens = core.TokenCount()
    tokens.input_tokens = 1000
    tokens.output_tokens = 500
    cost = calc.compute("gpt-4", tokens)
    assert abs(cost - 0.06) < 1e-6


def test_cost_calculator_unknown_provider():
    calc = core.CostCalculator()
    tokens = core.TokenCount()
    tokens.input_tokens = 100
    tokens.output_tokens = 100
    assert calc.compute("unknown", tokens) == 0.0


def test_percentile_binding():
    values = [1.0, 2.0, 3.0, 4.0, 5.0]
    assert core.percentile(values, 50) == 3.0
    assert core.percentile(values, 0) == 1.0
    assert core.percentile(values, 100) == 5.0
