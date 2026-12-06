import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))

import _ai_eval_core as core


def test_verdict_enum():
    assert core.Verdict.APPROVED.value == 0
    assert core.Verdict.REJECTED.value == 2


def test_testcase_roundtrip():
    tc = core.TestCase()
    tc.id = "py1"
    tc.domain = "math"
    tc.question = "1+1?"
    tc.expected_answer = "2"
    assert tc.id == "py1"


def test_runner_mock():
    r = core.TestRunner(lambda p: "2", "mock")
    tc = core.TestCase()
    tc.id = "py2"
    tc.domain = "d"
    tc.question = "q"
    tc.expected_answer = "2"
    res = r.run_case(tc)
    assert res.verdict == core.Verdict.APPROVED
    assert res.latency_ms >= 0
    assert len(res.audit_id) > 0


def test_audit_integrity():
    log = core.AuditLog()
    log.record("t1", "in", "out", "r")
    assert log.verify_integrity() is True


def test_aggregate_metrics():
    results = []
    r = core.TestRunner(lambda p: "ok", "mock")
    for i in range(10):
        tc = core.TestCase()
        tc.id = f"a{i}"
        tc.domain = "d"
        tc.question = "q"
        tc.expected_answer = "ok"
        results.append(r.run_case(tc))
    agg = core.aggregate(results)
    assert agg.total_cases == 10
    assert agg.approval_rate == 1.0
