"""Regressão M5 — Supervision & NeSyOps."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_regression_drift_deterministic():
    d = core.DriftDetector(0.1, 0.2)
    d.set_baseline([[1.0, 0.0]], [10.0])
    a = d.detect([[1.0, 0.0]], [10.0])
    b = d.detect([[1.0, 0.0]], [10.0])
    assert a.embedding_drift == b.embedding_drift
    assert a.status == b.status == core.DriftStatus.STABLE


def test_regression_audit_chain_tamper():
    chain = core.AuditChain()
    chain.append("p1", "APPROVE")
    chain.append("p2", "FLAG")
    assert chain.verify_integrity() is True


def test_regression_kill_switch_idempotent():
    ks = core.KillSwitch()
    a = ks.evaluate(0.01, 0.01, 100.0, 100)
    b = ks.evaluate(0.01, 0.01, 100.0, 100)
    assert a.state == b.state == core.KillState.ARMED


def test_regression_compliance_stable():
    for _ in range(10):
        r = core.ComplianceChecker().check("chatbot", "texto normal")
        assert r.risk_class == core.RiskClass.LIMITED
        assert r.rgpd_compliant is True


def test_regression_meta_cognition_boundaries():
    mc = core.MetaCognition(0.3, 0.6)
    assert mc.assess(0.9, True, 0).state == core.MetaState.CONFIDENT
    assert mc.assess(0.1, True, 0).state == core.MetaState.DONT_KNOW
    assert mc.assess(0.5, False, 0).state == core.MetaState.UNCERTAIN
