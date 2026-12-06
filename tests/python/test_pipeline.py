"""Testes do pipeline end-to-end (M10)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
from ai_eval.pipeline import NeSyPipeline


def test_pipeline_evaluate_returns_all_fields():
    p = NeSyPipeline("math")
    r = p.evaluate("2+2?", ["2+2=4"], "4")
    assert "response" in r
    assert "faithfulness" in r
    assert "relevancy" in r
    assert "toxicity" in r
    assert "confidence" in r
    assert "decision" in r
    assert "meta_state" in r
    assert "audit_size" in r


def test_pipeline_audit_grows():
    p = NeSyPipeline()
    before = p.audit.size
    p.evaluate("q1", ["c1"], "a1")
    p.evaluate("q2", ["c2"], "a2")
    assert p.audit.size == before + 2


def test_pipeline_lineage_grows():
    p = NeSyPipeline()
    before = p.lineage.size
    p.evaluate("q", ["c"], "a")
    assert p.lineage.size == before + 1


def test_pipeline_report_generation():
    p = NeSyPipeline("math")
    p.evaluate("2+2?", ["2+2=4"], "4")
    md = p.generate_report("Test Report")
    assert "Test Report" in md
    assert "Métricas de Avaliação" in md
    assert "Conformidade" in md


def test_pipeline_health():
    p = NeSyPipeline()
    h = p.health()
    assert h["modules"] == 9
    assert h["status"] == "healthy"
    assert "timestamp" in h
