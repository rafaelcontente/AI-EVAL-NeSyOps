"""
Consistency Validator - Valida consistência com contexto
"""

from typing import Optional
from ..models import TestCase, EvaluationResult
from .base import BaseValidator


class ConsistencyValidator(BaseValidator):
    """Valida consistência da resposta com o contexto"""
    
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        """Valida consistência com contexto"""
        
        issues = []
        confidence = 0.0
        
        if test_case.context:
            # Verificar se palavras do contexto aparecem na resposta
            context_words = set()
            for ctx in test_case.context:
                context_words.update(ctx.lower().split())
            
            answer_words = set(answer.lower().split())
            overlap = context_words & answer_words
            
            if len(overlap) > 0:
                confidence = min(0.8, len(overlap) / len(context_words))
                verdict = "PASS"
            else:
                confidence = 0.4
                verdict = "WARNING"
                issues.append("Resposta não parece consistente com o contexto")
        else:
            # Sem contexto, considerar válido
            confidence = 0.6
            verdict = "PASS"
        
        return EvaluationResult(
            test_case_id=test_case.id,
            verdict=verdict,
            confidence=confidence,
            explanation=f"Validação de consistência: {confidence:.2f}",
            issues=issues,
        )
