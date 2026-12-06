"""Regressão M7 — Reporting & Export."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_regression_template_deterministic():
    t = core.TemplateEngine()
    t.set("x", "1")
    a = t.render("{{x}}-{{x}}")
    b = t.render("{{x}}-{{x}}")
    assert a == b == "1-1"


def test_regression_report_json_stable():
    rb = core.ReportBuilder()
    rb.set_title("T")
    rb.set_author("A")
    rb.set_version("1.0")
    s = core.ReportSection()
    s.title = "S"
    s.content = "C"
    rb.add_section(s)
    a = rb.to_json()
    b = rb.to_json()
    assert a == b


def test_regression_audit_export_integrity():
    chain = core.AuditChain()
    chain.append("p1", "APPROVE")
    a = core.AuditExporter.export_chain(chain, "json")
    b = core.AuditExporter.export_chain(chain, "json")
    assert a.integrity_hash == b.integrity_hash


def test_regression_model_card_json():
    d = core.ModelCardData()
    d.model_name = "Test"
    d.model_version = "1.0"
    d.provider = "P"
    d.description = "D"
    d.intended_use = "U"
    a = core.ModelCard.to_json(d)
    b = core.ModelCard.to_json(d)
    assert a == b
