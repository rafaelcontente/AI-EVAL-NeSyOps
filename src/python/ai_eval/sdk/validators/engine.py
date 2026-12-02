"""
Validation Engine - Motor de validação que combina múltiplos validadores
"""

from typing import List, Optional
from ..models import TestCase, EvaluationResult
from .base import BaseValidator
from .accuracy import AccuracyValidator
from .consistency import ConsistencyValidator


class ValidationEngine:
    """Motor de validação que combina múltiplos validadores"""
    
    def __init__(self, validators: Optional[List[BaseValidator]] = None):
        """
        Inicializa o motor de validação
        
        Args:
            validators: Lista de validadores (usa padrão se None)
        """
        if validators is None:
            self.validators = [
                AccuracyValidator(),
                ConsistencyValidator(),
            ]
        else:
            self.validators = validators
    
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        """
        Valida usando todos os validadores e combina resultados
        
        Args:
            test_case: Caso de teste
            answer: Resposta a validar
            
        Returns:
            EvaluationResult combinado
        """
        results = [v.validate(test_case, answer) for v in self.validators]
        
        # Combinar resultados
        avg_confidence = sum(r.confidence for r in results) / len(results)
        
        # Determinar verdict baseado na confiança
        if avg_confidence >= 0.7:
            verdict = "PASS"
        elif avg_confidence >= 0.5:
            verdict = "WARNING"
        else:
            verdict = "FAIL"
        
        # Combinar issues
        all_issues = []
        for r in results:
            all_issues.extend(r.issues)
        
        # Combinar explicações
        explanation = "; ".join(r.explanation for r in results if r.explanation)
        
        return EvaluationResult(
            test_case_id=test_case.id,
            verdict=verdict,
            confidence=avg_confidence,
            explanation=explanation,
            issues=all_issues,
        )
    
    def add_validator(self, validator: BaseValidator):
        """Adiciona um validador"""
        self.validators.append(validator)
    
    def remove_validator(self, validator_type: type):
        """Remove validadores de um tipo específico"""
        self.validators = [v for v in self.validators if not isinstance(v, validator_type)]
