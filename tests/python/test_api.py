"""Testes de integração da API FastAPI (M8)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
from fastapi.testclient import TestClient

from ai_eval.api import app

client = TestClient(app)


def test_health_endpoint():
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["modules"] == 7
    assert data["status"] == "healthy"


def test_evaluate_endpoint():
    r = client.post(
        "/api/evaluate",
        json={
            "question": "2+2?",
            "context": ["2+2=4"],
            "expected_answer": "4",
            "domain": "math",
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert "response" in data
    assert "faithfulness" in data
    assert "decision" in data


def test_audit_endpoint():
    # Primeiro gera uma entrada
    client.post("/api/evaluate", json={"question": "q", "context": [], "expected_answer": "a"})
    r = client.get("/api/audit")
    assert r.status_code == 200
    data = r.json()
    assert data["entries"] >= 1


def test_compliance_endpoint():
    r = client.get("/api/compliance?use_case=chatbot&payload=texto normal")
    assert r.status_code == 200
    data = r.json()
    assert "risk_class" in data


def test_index_serves_ui():
    r = client.get("/")
    assert r.status_code == 200
    assert "AI EVAL NeSyOps" in r.text
