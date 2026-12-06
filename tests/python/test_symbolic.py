"""Testes M4 — Neuro-Symbolic via bindings."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_rule_engine_hard_violation():
    eng = core.RuleEngine()
    r = core.Rule()
    r.id = "r1"
    r.description = "area positiva"
    cond = core.Condition()
    cond.key = "area"
    cond.op = core.Op.EXISTS
    cond.values = []
    r.conditions = [cond]
    r.conclusion_key = "area_ok"
    r.conclusion_value = "yes"
    r.severity = core.Severity.HARD
    eng.add_rule(r)
    violations = eng.check({"area": "120"})  # area_ok ausente
    assert len(violations) == 1
    assert violations[0].severity == core.Severity.HARD
    assert "area_ok" in violations[0].explanation


def test_ontology_valid_and_invalid():
    o = core.Ontology()
    o.add_class("Imovel")
    o.add_class("Moradia", "Imovel")
    o.add_class("Numero")
    o.add_property("temQuartos", "Imovel", "Numero")
    assert o.is_subclass_of("Moradia", "Imovel") is True
    assert o.validate_triple("Moradia", "temQuartos", "Numero") is True
    assert o.validate_triple("Numero", "temQuartos", "Numero") is False
    assert "domínio" in o.last_error


def test_confidence_approve_and_reject():
    a = core.ConfidenceAssessor()
    r1 = a.assess([], 0.95, True)
    assert r1.decision == core.Decision.APPROVE
    v = core.Violation()
    v.rule_id = "x"
    v.severity = core.Severity.HARD
    v.explanation = "e"
    r2 = a.assess([v], 0.95, True)
    assert r2.decision == core.Decision.REJECT


def test_conformal_interval_contains():
    lo, hi = core.ConfidenceAssessor.conformal_interval(0.7, 0.2)
    assert lo <= 0.7 <= hi
