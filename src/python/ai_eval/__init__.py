"""AI EVAL NeSyOps — Neuro-Symbolic Evaluation Framework.

A production-grade framework for evaluating LLM outputs with
neuro-symbolic verification, audit trails, and compliance checks.
"""

import sys
import os as _os

# Adicionar build/ ao sys.path automaticamente para encontrar _ai_eval_core
_pkg_dir = _os.path.dirname(_os.path.abspath(__file__))
_repo_root = _os.path.abspath(_os.path.join(_pkg_dir, "..", "..", ".."))
_build_dir = _os.path.join(_repo_root, "build")

if _build_dir not in sys.path and _os.path.isdir(_build_dir):
    sys.path.insert(0, _build_dir)

# Validar que o core C++ está disponível
try:
    import _ai_eval_core  # noqa: F401
except ImportError as e:
    raise ImportError(
        f"Cannot load _ai_eval_core from {_build_dir}. "
        "Run 'make build' first to compile the C++ core."
    ) from e

__version__ = "1.0.0"
__author__ = "Rafael Contente"

from .pipeline import NeSyPipeline
from .orchestrator import NeSyOrchestrator

__all__ = [
    "NeSyPipeline",
    "NeSyOrchestrator",
]
