"""FastAPI backend — expõe os módulos C++ via REST."""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import List, Optional
import os, sys
from .provider_router import ProviderRouter
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
from ai_eval.orchestrator import NeSyOrchestrator

# Initialize provider router
provider_router = ProviderRouter()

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
    ui_path = os.path.join(os.path.dirname(__file__), "ui/templates/index.html")
    if os.path.exists(ui_path):
        with open(ui_path) as f:
            return f.read()
    return "<h1>AI EVAL NeSyOps</h1><p>UI not found.</p>"


@app.get("/api/providers")
async def list_providers():
    """List all configured LLM providers.
    
    Returns:
        {
            "available": ["openai", "anthropic", "ollama"],
            "default": "openai",
            "configured": {
                "openai": {
                    "type": "openai",
                    "enabled": true,
                    "model": "gpt-4"
                },
                ...
            }
        }
    """
    available = provider_router.list_available_providers()
    configured = {}
    
    for name, provider in provider_router.config.providers.items():
        configured[name] = {
            "type": provider.type,
            "enabled": provider.enabled,
            "model": provider.model,
            "base_url": provider.base_url,
            "max_tokens": provider.max_tokens,
            "temperature": provider.temperature,
            "valid": provider.validate()
        }
    
    return {
        "available": available,
        "default": provider_router.config.default_provider,
        "fallback": provider_router.config.fallback_provider,
        "configured": configured
    }


@app.post("/api/providers/{provider_name}/test")
async def test_provider(provider_name: str):
    """Test if a provider is working.
    
    Args:
        provider_name: Provider to test (openai, anthropic, ollama)
    
    Returns:
        {
            "status": "success" | "error",
            "provider": "openai",
            "response": "Hello",
            "response_time_ms": 1234.56
        }
    """
    result = provider_router.test_provider(provider_name)
    return result


@app.post("/api/evaluate")
async def evaluate_with_provider(
    question: str,
    context: list = None,
    provider: str = None
):
    """Evaluate question using specified LLM provider.
    
    Args:
        question: Question to answer
        context: Optional context passages
        provider: LLM provider to use (openai, anthropic, ollama)
    
    Returns:
        {
            "answer": "The answer is...",
            "provider": "openai",
            "metrics": {...}
        }
    """
    # Generate answer using specified provider
    if context:
        answer = provider_router.generate_with_context(
            question, context, provider
        )
    else:
        answer = provider_router.generate(question, provider)
    
    # Evaluate with NeSyOps
    orchestrator = NeSyOrchestrator()
    result = orchestrator.evaluate(
        question=question,
        response=answer,
        context=context or []
    )
    
    return {
        "answer": answer,
        "provider": provider or provider_router.config.default_provider,
        "metrics": result
    }

# Montar ficheiros estáticos
app.mount("/static", StaticFiles(directory='src/python/ai_eval/ui/static'), name="static")
