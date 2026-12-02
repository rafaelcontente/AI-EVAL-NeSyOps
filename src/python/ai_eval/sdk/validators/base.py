"""
Base Validator - Classe base para validadores
"""

from abc import ABC, abstractmethod
from typing import Optional

from ..models import TestCase, EvaluationResult


class BaseValidator(ABC):
    """Classe base para todos os validadores"""
    
    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}
    
    @abstractmethod
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        """
        Valida uma resposta
        
        Args:
            test_case: Caso de teste
            answer: Resposta a validar
            
        Returns:
            EvaluationResult com o resultado
        """
        pass
