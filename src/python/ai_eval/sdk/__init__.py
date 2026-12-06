"""
AI EVAL SDK - Sistema completo para developers
"""

from .evaluator import Evaluator
from .models import EvaluationResult, TestCase
from .reporting import ReportGenerator
from .validators import ValidationEngine

__all__ = [
    "Evaluator",
    "EvaluationResult",
    "TestCase",
    "ValidationEngine",
    "ReportGenerator",
]

__version__ = "2.0.0"
