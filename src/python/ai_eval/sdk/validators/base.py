"""
Base Validator - Classe base para validadores
"""

from abc import ABC, abstractmethod

from ai_eval.sdk.models import EvaluationResult, TestCase


class BaseValidator(ABC):
    """Classe base para todos os validadores"""

    def __init__(self, config: dict | None = None):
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
