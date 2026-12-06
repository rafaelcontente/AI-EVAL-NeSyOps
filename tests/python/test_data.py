"""Testes M6 — Data & Golden Datasets."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_golden_load_and_stats():
    ds = core.GoldenDataset()
    e1 = core.GoldenEntry()
    e1.id = "g1"
    e1.domain = "math"
    e1.question = "2+2?"
    e1.expected_answer = "4"
    e2 = core.GoldenEntry()
    e2.id = "g2"
    e2.domain = "geo"
    e2.question = "capital PT?"
    e2.expected_answer = "lisboa"
    ds.load([e1, e2], "v1.0")
    assert ds.version == "v1.0"
    assert len(ds.entries) == 2


def test_golden_filter_by_domain():
    ds = core.GoldenDataset()
    e1 = core.GoldenEntry()
    e1.id = "g1"
    e1.domain = "math"
    e1.question = "q"
    e1.expected_answer = "a"
    e2 = core.GoldenEntry()
    e2.id = "g2"
    e2.domain = "geo"
    e2.question = "q"
    e2.expected_answer = "a"
    ds.load([e1, e2], "v1.0")
    math = ds.filter_by_domain("math")
    assert len(math) == 1


def test_golden_hash_stable():
    ds = core.GoldenDataset()
    e = core.GoldenEntry()
    e.id = "g1"
    e.domain = "d"
    e.question = "q"
    e.expected_answer = "a"
    ds.load([e], "v1.0")
    h1 = ds.content_hash
    ds.load([e], "v1.0")
    h2 = ds.content_hash
    assert h1 == h2


def test_generator_deterministic():
    gen = core.TestCaseGenerator(42)
    t = core.Template()
    t.domain = "math"
    t.question_patterns = ["Quanto é {a}+{b}?"]
    gen.add_template(t)
    a = gen.generate(5, "math")
    b = gen.generate(5, "math")
    assert a == b


def test_validator_pass_and_fail():
    v = core.DataValidator()
    v.add_rule(core.DataValidator.non_empty("name"))
    r1 = v.validate([("name", "ok")])
    r2 = v.validate([("name", "")])
    assert r1.valid is True
    assert r2.valid is False


def test_lineage_trace():
    lin = core.DataLineage()
    root = lin.add_node("file:golden.json", "load", "")
    child = lin.add_node("api:filter", "filter:domain=math", root)
    chain = lin.trace(child)
    assert len(chain) == 2
    assert chain[0].id == root
