"""
Accuracy Validator - Valida precisão das respostas
"""

from ai_eval.sdk.models import EvaluationResult, TestCase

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
        # Sem resposta esperada, validar se há conteúdo
        elif len(answer.strip()) > 10:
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
