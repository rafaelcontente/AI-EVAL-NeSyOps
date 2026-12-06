"""Testes M5 — Supervision & NeSyOps."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_drift_stable():
    d = core.DriftDetector(0.1, 0.2)
    base = [[1.0, 0.0], [0.0, 1.0]]
    vals = [10.0, 20.0]
    d.set_baseline(base, vals)
    r = d.detect(base, vals)
    assert r.status == core.DriftStatus.STABLE


def test_drift_critical():
    d = core.DriftDetector(0.1, 0.2)
    d.set_baseline([[1.0, 0.0]], [10.0])
    r = d.detect([[-1.0, 0.0]], [100.0])
    assert r.status == core.DriftStatus.CRITICAL


def test_kill_switch_healthy():
    ks = core.KillSwitch()
    r = ks.evaluate(0.01, 0.01, 100.0, 100)
    assert r.state == core.KillState.ARMED


def test_kill_switch_triggered():
    ks = core.KillSwitch()
    r = ks.evaluate(0.5, 0.01, 100.0, 100)
    assert r.state == core.KillState.TRIGGERED


def test_audit_chain_integrity():
    chain = core.AuditChain()
    chain.append("p1", "APPROVE")
    chain.append("p2", "FLAG")
    assert chain.verify_integrity() is True
    assert chain.size == 2


def test_compliance_high_risk():
    r = core.ComplianceChecker.classify_risk("credit_scoring")
    assert r == core.RiskClass.HIGH


def test_compliance_pii():
    assert core.ComplianceChecker.contains_pii("user@example.com") is True
    assert core.ComplianceChecker.contains_pii("texto normal") is False


def test_meta_cognition_confident():
    mc = core.MetaCognition()
    r = mc.assess(0.95, True, 0)
    assert r.state == core.MetaState.CONFIDENT
    assert r.should_escalate is False


def test_meta_cognition_dont_know():
    mc = core.MetaCognition()
    r = mc.assess(0.1, True, 0)
    assert r.state == core.MetaState.DONT_KNOW
    assert r.should_escalate is True
