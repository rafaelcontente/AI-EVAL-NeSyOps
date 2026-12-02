"""
AI EVAL SDK - Sistema completo para developers
"""

from .evaluator import Evaluator
from .models import EvaluationResult, TestCase
from .validators import ValidationEngine
from .reporting import ReportGenerator

__all__ = [
    'Evaluator',
    'EvaluationResult',
    'TestCase',
    'ValidationEngine',
    'ReportGenerator',
]

__version__ = "2.0.0"
