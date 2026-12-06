"""Regressão da API (M8)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
from fastapi.testclient import TestClient

from ai_eval.api import app

client = TestClient(app)


def test_regression_health_deterministic():
    a = client.get("/api/health").json()
    b = client.get("/api/health").json()
    assert a["modules"] == b["modules"] == 7


def test_regression_evaluate_stable():
    payload = {"question": "q", "context": ["c"], "expected_answer": "a", "domain": "d"}
    a = client.post("/api/evaluate", json=payload).json()
    b = client.post("/api/evaluate", json=payload).json()
    assert a["verdict"] == b["verdict"]
    assert a["decision"] == b["decision"]


def test_regression_audit_grows():
    before = client.get("/api/audit").json()["entries"]
    client.post("/api/evaluate", json={"question": "x", "context": [], "expected_answer": "y"})
    after = client.get("/api/audit").json()["entries"]
    assert after == before + 1


def test_regression_compliance_idempotent():
    a = client.get("/api/compliance?use_case=chatbot&payload=ok").json()
    b = client.get("/api/compliance?use_case=chatbot&payload=ok").json()
    assert a["risk_class"] == b["risk_class"]
