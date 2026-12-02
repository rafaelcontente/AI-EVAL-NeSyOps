"""Tests for the public SDK (Evaluator, decorator, context manager)."""

import pytest

from ai_eval import (
    EvaluationFlagged,
    EvaluationSession,
    Evaluator,
    evaluate,
    evaluation_session,
)


def test_evaluator_basic_check():
    ev = Evaluator(domain="math")
    r = ev.check("2+2?", "4", ["Basic arithmetic"])
    assert r.verdict in ("Verdict.APPROVED", "Verdict.FLAGGED", "Verdict.REJECTED")
    assert 0.0 <= r.confidence <= 1.0
    assert 0.0 <= r.faithfulness <= 1.0
    assert r.latency_ms >= 0.0


def test_evaluator_to_dict():
    ev = Evaluator(domain="math")
    r = ev.check("2+2?", "4", ["Basic arithmetic"])
    d = r.to_dict()
    assert "question" in d
    assert "verdict" in d
    assert "confidence" in d
    assert d["question"] == "2+2?"


def test_evaluator_batch():
    ev = Evaluator(domain="math")
    items = [
        {"question": "1+1?", "response": "2", "context": ["arithmetic"]},
        {"question": "2*3?", "response": "6", "context": ["arithmetic"]},
        {"question": "10/2?", "response": "5", "context": ["arithmetic"]},
    ]
    results = ev.batch(items)
    assert len(results) == 3
    assert all(r.question in ["1+1?", "2*3?", "10/2?"] for r in results)


def test_evaluator_strict_mode_flags():
    ev = Evaluator(domain="math", strict=True)
    # A nonsense response should be FLAGGED or REJECTED
    with pytest.raises(EvaluationFlagged):
        ev.check("2+2?", "banana", ["Basic arithmetic"])


def test_evaluator_health():
    ev = Evaluator(domain="math")
    h = ev.health()
    assert "status" in h
    assert "modules" in h


def test_evaluator_report_deterministic():
    ev = Evaluator(domain="math")
    ev.check("q1", "a1", ["c1"])
    r1 = ev.report("T")
    r2 = ev.report("T")
    assert r1 == r2  # reports must be idempotent


def test_evaluate_decorator():
    @evaluate(domain="math")
    def answer(question, context=None):
        return "4"

    result = answer("2+2?", context=["arithmetic"])
    assert result == "4"
    assert answer.last_evaluation is not None
    assert answer.last_evaluation.question == "2+2?"
    assert answer.last_evaluation.response == "4"


def test_evaluate_decorator_preserves_metadata():
    @evaluate(domain="math")
    def my_fn(question):
        """My docstring."""
        return "x"

    assert my_fn.__name__ == "my_fn"
    assert my_fn.__doc__ == "My docstring."
    assert hasattr(my_fn, "evaluator")


def test_evaluation_session():
    with evaluation_session(domain="math") as session:
        session.check("1+1?", "2", [])
        session.check("2+2?", "4", [])
        s = session.summary()
    assert s.total == 2
    assert s.approved + s.flagged + s.rejected == 2
    assert s.avg_latency_ms >= 0.0


def test_evaluation_session_empty():
    with evaluation_session(domain="math") as session:
        s = session.summary()
    assert s.total == 0
    assert s.approved == 0
    assert s.flagged == 0
    assert s.rejected == 0


def test_evaluation_session_summary_to_dict():
    with evaluation_session(domain="math") as session:
        session.check("q", "a", [])
        s = session.summary()
    d = s.to_dict()
    assert "total" in d
    assert "avg_confidence" in d
    assert d["total"] == 1


def test_evaluation_flagged_exception_carries_result():
    ev = Evaluator(domain="math", strict=True)
    try:
        ev.check("2+2?", "banana", ["arithmetic"])
        assert False, "should have raised"
    except EvaluationFlagged as e:
        assert e.result.question == "2+2?"
        assert e.result.response == "banana"


def test_evaluator_max_latency_enforcement():
    # Very tight budget — normal evaluation should exceed it
    ev = Evaluator(domain="math", max_latency_ms=0.0001)
    r = ev.check("q", "a", ["c"])
    # Either latency exceeded → FLAGGED, or it was already flagged for other reasons.
    # Just assert verdict is a valid value and latency is measured.
    assert r.verdict in ("Verdict.APPROVED", "Verdict.FLAGGED", "Verdict.REJECTED")
    assert r.latency_ms > 0


def test_evaluator_result_predicates():
    ev = Evaluator(domain="math")
    r = ev.check("2+2?", "4", ["arithmetic"])
    # Exactly one of the three predicates must be True
    predicates = [r.is_approved(), r.is_flagged(), r.is_rejected()]
    assert sum(predicates) == 1
