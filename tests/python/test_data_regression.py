"""Regressão M6 — Data & Golden Datasets."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


def test_regression_golden_hash_deterministic():
    ds = core.GoldenDataset()
    e = core.GoldenEntry()
    e.id = "g1"
    e.domain = "d"
    e.question = "q"
    e.expected_answer = "a"
    ds.load([e], "v1.0")
    a = ds.content_hash
    b = ds.content_hash
    assert a == b


def test_regression_generator_seed_stable():
    gen = core.TestCaseGenerator(123)
    t = core.Template()
    t.domain = "math"
    t.question_patterns = ["Q {a}+{b}?"]
    gen.add_template(t)
    a = gen.generate(3, "math")
    b = gen.generate(3, "math")
    assert a == b


def test_regression_validator_idempotent():
    v = core.DataValidator()
    v.add_rule(core.DataValidator.non_empty("x"))
    fields = [("x", "ok")]
    a = v.validate(fields)
    b = v.validate(fields)
    assert a.valid == b.valid is True


def test_regression_lineage_chain_stable():
    lin = core.DataLineage()
    a = lin.add_node("src", "load", "")
    b = lin.add_node("a", "t1", a)
    c = lin.add_node("b", "t2", b)
    chain1 = lin.trace(c)
    chain2 = lin.trace(c)
    assert [n.id for n in chain1] == [n.id for n in chain2]
