"""FastAPI backend — expõe os módulos C++ via REST."""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import List, Optional
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
from ai_eval.orchestrator import NeSyOrchestrator

app = FastAPI(title="AI EVAL NeSyOps", version="0.8.0")
orch = NeSyOrchestrator()

# --- Modelos de pedido ---
class EvalRequest(BaseModel):
    question: str
    context: List[str] = []
    expected_answer: Optional[str] = None
    domain: str = "general"

class HealthResponse(BaseModel):
    modules: int
    audit_entries: int
    status: str

# --- Endpoints ---
@app.get("/api/health", response_model=HealthResponse)
def health():
    return orch.health()

@app.post("/api/evaluate")
def evaluate(req: EvalRequest):
    try:
        return orch.evaluate(
            question=req.question,
            context=req.context,
            expected_answer=req.expected_answer or "",
            domain=req.domain,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/audit")
def audit():
    return {"entries": orch.audit_chain.size, "json": orch.audit_chain.to_json()}

@app.get("/api/compliance")
def compliance(use_case: str = "ai_evaluation", payload: str = "texto normal"):
    r = orch.compliance.check(use_case, payload)
    return {
        "risk_class": int(r.risk_class),
        "rgpd_compliant": r.rgpd_compliant,
        "issues": list(r.issues),
        "explanation": r.explanation,
    }

@app.get("/", response_class=HTMLResponse)
def index():
    ui_path = os.path.join(os.path.dirname(__file__), "../../../ui/index.html")
    if os.path.exists(ui_path):
        with open(ui_path) as f:
            return f.read()
    return "<h1>AI EVAL NeSyOps</h1><p>UI not found.</p>"
