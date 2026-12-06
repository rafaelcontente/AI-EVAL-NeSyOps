"""Regressão M4 — determinismo e estabilidade simbólica."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def _make_engine():
    eng = core.RuleEngine()
    r = core.Rule()
    r.id = "reg1"
    r.description = "coerencia quartos/area"
    c = core.Condition()
    c.key = "rooms"
    c.op = core.Op.EQ
    c.values = ["4"]
    r.conditions = [c]
    r.conclusion_key = "area_min"
    r.conclusion_value = "100"
    r.severity = core.Severity.SOFT
    eng.add_rule(r)
    return eng


def test_regression_rules_deterministic():
    eng = _make_engine()
    store = {"rooms": "4"}
    a = eng.check(store)
    b = eng.check(store)
    assert [v.rule_id for v in a] == [v.rule_id for v in b] == ["reg1"]


def test_regression_ontology_stable():
    o = core.Ontology()
    o.add_class("A")
    o.add_class("B", "A")
    o.add_property("p", "A", "B")
    for _ in range(10):
        assert o.validate_triple("B", "p", "B") is True
        assert o.validate_triple("A", "p", "A") is False


def test_regression_decision_boundaries():
    a = core.ConfidenceAssessor()
    a.approve_threshold = 0.8
    a.escalate_threshold = 0.5
    assert a.assess([], 0.9, True).decision == core.Decision.APPROVE
    assert a.assess([], 0.6, True).decision == core.Decision.FLAG
    assert a.assess([], 0.3, True).decision == core.Decision.ESCALATE
