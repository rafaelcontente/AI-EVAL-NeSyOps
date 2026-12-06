"""Testes de integração: simula pipeline completo."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core

GOLDEN = [
    ("g1", "math", "2+2?", "4"),
    ("g2", "geo", "capital PT?", "lisboa"),
]


def _provider(prompt):
    if "2+2" in prompt:
        return "4"
    if "capital" in prompt:
        return "Lisboa"
    return "unknown"


def test_regression_golden_stability():
    r = core.TestRunner(_provider, "mock")
    batch_a, batch_b = [], []
    for _ in range(2):
        batch = []
        for tid, dom, q, exp in GOLDEN:
            tc = core.TestCase()
            tc.id, tc.domain, tc.question, tc.expected_answer = tid, dom, q, exp
            batch.append(r.run_case(tc))
        if not batch_a:
            batch_a = batch
        else:
            batch_b = batch
    assert [x.verdict for x in batch_a] == [core.Verdict.APPROVED] * 2
    assert [x.verdict for x in batch_a] == [x.verdict for x in batch_b]


def test_regression_audit_unique():
    r = core.TestRunner(_provider, "mock")
    ids = set()
    for tid, dom, q, exp in GOLDEN:
        tc = core.TestCase()
        tc.id, tc.domain, tc.question, tc.expected_answer = tid, dom, q, exp
        res = r.run_case(tc)
        ids.add(res.audit_id)
    assert len(ids) == len(GOLDEN)


def test_regression_aggregate_deterministic():
    r = core.TestRunner(_provider, "mock")
    results = []
    for tid, dom, q, exp in GOLDEN * 5:
        tc = core.TestCase()
        tc.id, tc.domain, tc.question, tc.expected_answer = tid + "x", dom, q, exp
        results.append(r.run_case(tc))
    a = core.aggregate(results)
    b = core.aggregate(results)
    assert a.approval_rate == b.approval_rate
    assert a.total_cases == 10
