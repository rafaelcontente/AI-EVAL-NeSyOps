"""Testes M7 — Reporting & Export."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_template_simple_substitution():
    t = core.TemplateEngine()
    t.set("name", "Alice")
    t.set("role", "engineer")
    assert t.render("Hello {{name}}, you are {{role}}.") == "Hello Alice, you are engineer."


def test_template_missing_placeholder():
    t = core.TemplateEngine()
    t.set("x", "1")
    assert t.render("{{x}} and {{y}}") == "1 and {{y}}"


def test_report_builder_json():
    rb = core.ReportBuilder()
    rb.set_title("Test")
    rb.set_author("Rafael")
    rb.set_version("1.0")
    s = core.ReportSection()
    s.title = "Metrics"
    s.content = "All good"
    s.add_metric("accuracy", "0.95")
    rb.add_section(s)
    json = rb.to_json()
    assert "Test" in json
    assert "accuracy" in json


def test_report_builder_markdown():
    rb = core.ReportBuilder()
    rb.set_title("MD")
    rb.set_author("R")
    rb.set_version("1.0")
    s = core.ReportSection()
    s.title = "Sec"
    s.content = "Content"
    rb.add_section(s)
    md = rb.to_markdown()
    assert "# MD" in md
    assert "## Sec" in md


def test_audit_exporter_chain_json():
    chain = core.AuditChain()
    chain.append("p1", "APPROVE")
    chain.append("p2", "FLAG")
    exp = core.AuditExporter.export_chain(chain, "json")
    assert exp.format == "json"
    assert exp.entry_count == 2
    assert "p1" in exp.content
    assert len(exp.integrity_hash) == 64


def test_model_card_markdown():
    d = core.ModelCardData()
    d.model_name = "GPT-4"
    d.model_version = "1.0"
    d.provider = "OpenAI"
    d.description = "LLM"
    d.intended_use = "General"
    d.limitations = ["May hallucinate"]
    d.metrics = [("accuracy", "0.95")]
    md = core.ModelCard.to_markdown(d)
    assert "GPT-4" in md
    assert "May hallucinate" in md
