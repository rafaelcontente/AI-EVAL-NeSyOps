"""
Evaluator - Classe principal para avaliação
"""

from typing import List, Optional, Union
from datetime import datetime
import json

from .models import TestCase, EvaluationResult, Metrics
from .validators import ValidationEngine
from .reporting import ReportGenerator


class Evaluator:
    """
    Classe principal para avaliação de LLMs
    
    Exemplo de uso:
        evaluator = Evaluator()
        result = evaluator.evaluate(
            question="Qual a capital de Portugal?",
            answer="Lisboa",
            context=["Portugal é um país da Europa"]
        )
        print(result.verdict)  # PASS
    """
    
    def __init__(
        self,
        config: Optional[dict] = None,
        validation_engine: Optional[ValidationEngine] = None,
    ):
        """
        Inicializa o Evaluator
        
        Args:
            config: Configuração opcional
            validation_engine: Motor de validação personalizado
        """
        self.config = config or {}
        self.validator = validation_engine or ValidationEngine()
        self.results: List[EvaluationResult] = []
    
    def evaluate(
        self,
        question: str,
        answer: str,
        expected_answer: Optional[str] = None,
        context: Optional[List[str]] = None,
        domain: str = "general",
    ) -> EvaluationResult:
        """
        Avalia uma resposta
        
        Args:
            question: Pergunta feita
            answer: Resposta gerada
            expected_answer: Resposta esperada (opcional)
            context: Contexto adicional (opcional)
            domain: Domínio da avaliação
            
        Returns:
            EvaluationResult com o resultado da avaliação
        """
        # Criar test case
        test_case = TestCase(
            id=f"eval_{len(self.results)}",
            question=question,
            expected_answer=expected_answer,
            context=context or [],
            domain=domain,
        )
        
        # Validar
        result = self.validator.validate(test_case, answer)
        
        # Armazenar resultado
        self.results.append(result)
        
        return result
    
    def evaluate_batch(
        self,
        test_cases: List[TestCase],
        answers: List[str],
    ) -> List[EvaluationResult]:
        """
        Avalia múltiplos casos de teste
        
        Args:
            test_cases: Lista de casos de teste
            answers: Lista de respostas
            
        Returns:
            Lista de resultados
        """
        if len(test_cases) != len(answers):
            raise ValueError("Número de test cases e answers deve ser igual")
        
        results = []
        for test_case, answer in zip(test_cases, answers):
            result = self.validator.validate(test_case, answer)
            results.append(result)
            self.results.append(result)
        
        return results
    
    def get_metrics(self) -> Metrics:
        """
        Calcula métricas agregadas
        
        Returns:
            Metrics com métricas agregadas
        """
        if not self.results:
            return Metrics()
        
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        
        accuracy = passed / total if total > 0 else 0.0
        
        # Calcular confiança média
        avg_confidence = sum(r.confidence for r in self.results) / total
        
        return Metrics(
            accuracy=accuracy,
            precision=avg_confidence,
            recall=avg_confidence,
            f1_score=avg_confidence,
            custom={'total_evaluations': total, 'passed': passed},
        )
    
    def generate_report(
        self,
        format: str = "text",
        output_file: Optional[str] = None,
    ) -> str:
        """
        Gera relatório das avaliações
        
        Args:
            format: Formato do relatório (text, json, html)
            output_file: Ficheiro de saída (opcional)
            
        Returns:
            Relatório como string
        """
        generator = ReportGenerator(self.results, self.get_metrics())
        report = generator.generate(format=format)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"📄 Relatório guardado em: {output_file}")
        
        return report
    
    def clear(self):
        """Limpa resultados armazenados"""
        self.results = []
    
    def __repr__(self):
        return f"Evaluator(results={len(self.results)})"
