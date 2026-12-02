"""
Accuracy Validator - Valida precisão das respostas
"""

from typing import Optional
from ..models import TestCase, EvaluationResult
from .base import BaseValidator


class AccuracyValidator(BaseValidator):
    """Valida a precisão das respostas"""
    
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        """Valida precisão comparando com resposta esperada"""
        
        issues = []
        confidence = 0.0
        
        if test_case.expected_answer:
            # Comparação simples (pode ser melhorada)
            if test_case.expected_answer.lower() in answer.lower():
                confidence = 0.9
                verdict = "PASS"
            else:
                confidence = 0.3
                verdict = "FAIL"
                issues.append("Resposta não contém a resposta esperada")
        else:
            # Sem resposta esperada, validar se há conteúdo
            if len(answer.strip()) > 10:
                confidence = 0.7
                verdict = "PASS"
            else:
                confidence = 0.2
                verdict = "WARNING"
                issues.append("Resposta muito curta")
        
        return EvaluationResult(
            test_case_id=test_case.id,
            verdict=verdict,
            confidence=confidence,
            explanation=f"Validação de precisão: {confidence:.2f}",
            issues=issues,
        )
