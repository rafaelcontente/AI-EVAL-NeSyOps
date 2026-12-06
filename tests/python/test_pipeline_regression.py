"""Regressão do pipeline end-to-end (M10)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
from ai_eval.pipeline import NeSyPipeline


def test_regression_pipeline_deterministic():
    p1 = NeSyPipeline("math")
    p2 = NeSyPipeline("math")
    r1 = p1.evaluate("2+2?", ["2+2=4"], "4")
    r2 = p2.evaluate("2+2?", ["2+2=4"], "4")
    assert r1["verdict"] == r2["verdict"]
    assert r1["decision"] == r2["decision"]


def test_regression_report_stable():
    p = NeSyPipeline("math")
    p.evaluate("q", ["c"], "a")
    a = p.generate_report("T")
    b = p.generate_report("T")
    assert a == b


def test_regression_health_fields():
    p = NeSyPipeline()
    a = p.health()
    b = p.health()
    assert a["modules"] == b["modules"] == 9
    assert a["status"] == b["status"] == "healthy"
