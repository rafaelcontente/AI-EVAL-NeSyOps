"""AI EVAL NeSyOps — Neuro-Symbolic Evaluation Framework.

Public SDK for evaluating LLM outputs with faithfulness, compliance,
audit trails and neuro-symbolic verification.

Quick start:
    >>> from ai_eval import Evaluator
    >>> ev = Evaluator(domain="general")
    >>> result = ev.check("What is 2+2?", "4", ["Basic arithmetic"])
    >>> print(result.verdict, result.confidence)

    >>> from ai_eval import evaluate, evaluation_session
"""

import os as _os
import sys as _sys

# Auto-discover the C++ core from build/
_pkg_dir = _os.path.dirname(_os.path.abspath(__file__))
_repo_root = _os.path.abspath(_os.path.join(_pkg_dir, "..", "..", ".."))
_build_dir = _os.path.join(_repo_root, "build")
if _build_dir not in _sys.path and _os.path.isdir(_build_dir):
    _sys.path.insert(0, _build_dir)

__version__ = "1.0.0"
__author__ = "Rafael Contente"

from .evaluator import (  # noqa: E402
    EvaluationFlagged,
    EvaluationResult,
    EvaluationSession,
    Evaluator,
    evaluate,
    evaluation_session,
)
from .orchestrator import NeSyOrchestrator  # noqa: E402
from .pipeline import NeSyPipeline  # noqa: E402

__all__ = [
    # SDK (public)
    "Evaluator",
    "EvaluationResult",
    "EvaluationSession",
    "EvaluationFlagged",
    "evaluate",
    "evaluation_session",
    # Internals (advanced)
    "NeSyPipeline",
    "NeSyOrchestrator",
]
