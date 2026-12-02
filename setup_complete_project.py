import os
import sys
from pathlib import Path

def create_directory_structure():
    """Cria a estrutura completa de diretórios"""
    
    print("🏗️  Criando estrutura completa do projeto...")
    
    # Diretórios principais
    dirs = [
        # SDK (para developers)
        "src/python/ai_eval/sdk",
        "src/python/ai_eval/sdk/models",
        "src/python/ai_eval/sdk/validators",
        "src/python/ai_eval/sdk/reporting",
        
        # CLI/UI (para não-developers)
        "src/python/ai_eval/cli",
        "src/python/ai_eval/ui",
        "src/python/ai_eval/ui/templates",
        "src/python/ai_eval/ui/static",
        
        # LLM Integration
        "src/python/ai_eval/llm",
        "src/python/ai_eval/llm/providers",
        
        # Tests
        "tests/unit",
        "tests/integration",
        "tests/e2e",
        
        # Examples
        "examples/sdk_examples",
        "examples/cli_examples",
        "examples/llm_examples",
        
        # Docs
        "docs/sdk",
        "docs/cli",
        "docs/llm",
        "docs/api",
        
        # Config
        "config",
        "scripts",
    ]
    
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"  📁 {d}")
    
    print("✅ Estrutura de diretórios criada\n")

def create_sdk_core():
    """Cria o core do SDK para developers"""
    
    print("🔧 Criando SDK Core...")
    
    # SDK __init__.py
    sdk_init = """\"\"\"
AI EVAL SDK - Sistema completo para developers
\"\"\"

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
"""
    
    with open("src/python/ai_eval/sdk/__init__.py", "w") as f:
        f.write(sdk_init)
    
    # Models
    models_init = """\"\"\"
Modelos de dados para o SDK
\"\"\"

from .test_case import TestCase
from .evaluation_result import EvaluationResult
from .metrics import Metrics

__all__ = ['TestCase', 'EvaluationResult', 'Metrics']
"""
    
    with open("src/python/ai_eval/sdk/models/__init__.py", "w") as f:
        f.write(models_init)
    
    # TestCase model
    test_case = """\"\"\"
TestCase - Modelo para casos de teste
\"\"\"

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class TestCase:
    \"\"\"Representa um caso de teste\"\"\"
    
    id: str
    question: str
    expected_answer: Optional[str] = None
    context: List[str] = field(default_factory=list)
    domain: str = "general"
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        \"\"\"Converte para dicionário\"\"\"
        return {
            'id': self.id,
            'question': self.question,
            'expected_answer': self.expected_answer,
            'context': self.context,
            'domain': self.domain,
            'metadata': self.metadata,
            'created_at': self.created_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'TestCase':
        \"\"\"Cria a partir de dicionário\"\"\"
        return cls(
            id=data['id'],
            question=data['question'],
            expected_answer=data.get('expected_answer'),
            context=data.get('context', []),
            domain=data.get('domain', 'general'),
            metadata=data.get('metadata', {}),
        )
"""
    
    with open("src/python/ai_eval/sdk/models/test_case.py", "w") as f:
        f.write(test_case)
    
    # EvaluationResult model
    eval_result = """\"\"\"
EvaluationResult - Modelo para resultados de avaliação
\"\"\"

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class EvaluationResult:
    \"\"\"Representa o resultado de uma avaliação\"\"\"
    
    test_case_id: str
    verdict: str  # PASS, FAIL, WARNING
    confidence: float
    metrics: Dict[str, float] = field(default_factory=dict)
    explanation: str = ""
    issues: List[str] = field(default_factory=list)
    evaluated_at: datetime = field(default_factory=datetime.now)
    
    @property
    def passed(self) -> bool:
        \"\"\"Verifica se passou\"\"\"
        return self.verdict == 'PASS'
    
    @property
    def failed(self) -> bool:
        \"\"\"Verifica se falhou\"\"\"
        return self.verdict == 'FAIL'
    
    def to_dict(self) -> dict:
        \"\"\"Converte para dicionário\"\"\"
        return {
            'test_case_id': self.test_case_id,
            'verdict': self.verdict,
            'confidence': self.confidence,
            'metrics': self.metrics,
            'explanation': self.explanation,
            'issues': self.issues,
            'evaluated_at': self.evaluated_at.isoformat(),
        }
    
    def to_json(self) -> str:
        \"\"\"Converte para JSON\"\"\"
        import json
        return json.dumps(self.to_dict(), indent=2)
"""
    
    with open("src/python/ai_eval/sdk/models/evaluation_result.py", "w") as f:
        f.write(eval_result)
    
    # Metrics model
    metrics = """\"\"\"
Metrics - Modelo para métricas de avaliação
\"\"\"

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Metrics:
    \"\"\"Métricas de avaliação\"\"\"
    
    accuracy: float = 0.0
    precision: float = 0.0
    recall: float = 0.0
    f1_score: float = 0.0
    custom: Dict[str, float] = field(default_factory=dict)
    
    @property
    def overall_score(self) -> float:
        \"\"\"Score geral baseado nas métricas\"\"\"
        scores = [self.accuracy, self.precision, self.recall, self.f1_score]
        scores.extend(self.custom.values())
        return sum(scores) / len(scores) if scores else 0.0
    
    def to_dict(self) -> dict:
        \"\"\"Converte para dicionário\"\"\"
        return {
            'accuracy': self.accuracy,
            'precision': self.precision,
            'recall': self.recall,
            'f1_score': self.f1_score,
            'custom': self.custom,
            'overall_score': self.overall_score,
        }
"""
    
    with open("src/python/ai_eval/sdk/models/metrics.py", "w") as f:
        f.write(metrics)
    
    print("✅ SDK Core criado\n")

def create_sdk_evaluator():
    """Cria o Evaluator principal do SDK"""
    
    print("🔧 Criando SDK Evaluator...")
    
    evaluator = """\"\"\"
Evaluator - Classe principal para avaliação
\"\"\"

from typing import List, Optional, Union
from datetime import datetime
import json

from .models import TestCase, EvaluationResult, Metrics
from .validators import ValidationEngine
from .reporting import ReportGenerator


class Evaluator:
    \"\"\"
    Classe principal para avaliação de LLMs
    
    Exemplo de uso:
        evaluator = Evaluator()
        result = evaluator.evaluate(
            question="Qual a capital de Portugal?",
            answer="Lisboa",
            context=["Portugal é um país da Europa"]
        )
        print(result.verdict)  # PASS
    \"\"\"
    
    def __init__(
        self,
        config: Optional[dict] = None,
        validation_engine: Optional[ValidationEngine] = None,
    ):
        \"\"\"
        Inicializa o Evaluator
        
        Args:
            config: Configuração opcional
            validation_engine: Motor de validação personalizado
        \"\"\"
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
        \"\"\"
        Avalia uma resposta
        
        Args:
            question: Pergunta feita
            answer: Resposta gerada
            expected_answer: Resposta esperada (opcional)
            context: Contexto adicional (opcional)
            domain: Domínio da avaliação
            
        Returns:
            EvaluationResult com o resultado da avaliação
        \"\"\"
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
        \"\"\"
        Avalia múltiplos casos de teste
        
        Args:
            test_cases: Lista de casos de teste
            answers: Lista de respostas
            
        Returns:
            Lista de resultados
        \"\"\"
        if len(test_cases) != len(answers):
            raise ValueError("Número de test cases e answers deve ser igual")
        
        results = []
        for test_case, answer in zip(test_cases, answers):
            result = self.validator.validate(test_case, answer)
            results.append(result)
            self.results.append(result)
        
        return results
    
    def get_metrics(self) -> Metrics:
        \"\"\"
        Calcula métricas agregadas
        
        Returns:
            Metrics com métricas agregadas
        \"\"\"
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
        \"\"\"
        Gera relatório das avaliações
        
        Args:
            format: Formato do relatório (text, json, html)
            output_file: Ficheiro de saída (opcional)
            
        Returns:
            Relatório como string
        \"\"\"
        generator = ReportGenerator(self.results, self.get_metrics())
        report = generator.generate(format=format)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"📄 Relatório guardado em: {output_file}")
        
        return report
    
    def clear(self):
        \"\"\"Limpa resultados armazenados\"\"\"
        self.results = []
    
    def __repr__(self):
        return f"Evaluator(results={len(self.results)})"
"""
    
    with open("src/python/ai_eval/sdk/evaluator.py", "w") as f:
        f.write(evaluator)
    
    print("✅ SDK Evaluator criado\n")

def create_validators():
    """Cria o sistema de validadores"""
    
    print("🔧 Criando sistema de validadores...")
    
    validators_init = """\"\"\"
Validation Engine - Sistema de validação
\"\"\"

from .engine import ValidationEngine
from .base import BaseValidator
from .accuracy import AccuracyValidator
from .consistency import ConsistencyValidator

__all__ = [
    'ValidationEngine',
    'BaseValidator',
    'AccuracyValidator',
    'ConsistencyValidator',
]
"""
    
    with open("src/python/ai_eval/sdk/validators/__init__.py", "w") as f:
        f.write(validators_init)
    
    # Base validator
    base_validator = """\"\"\"
Base Validator - Classe base para validadores
\"\"\"

from abc import ABC, abstractmethod
from typing import Optional

from ..models import TestCase, EvaluationResult


class BaseValidator(ABC):
    \"\"\"Classe base para todos os validadores\"\"\"
    
    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}
    
    @abstractmethod
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        \"\"\"
        Valida uma resposta
        
        Args:
            test_case: Caso de teste
            answer: Resposta a validar
            
        Returns:
            EvaluationResult com o resultado
        \"\"\"
        pass
"""
    
    with open("src/python/ai_eval/sdk/validators/base.py", "w") as f:
        f.write(base_validator)
    
    # Accuracy validator
    accuracy_validator = """\"\"\"
Accuracy Validator - Valida precisão das respostas
\"\"\"

from typing import Optional
from ..models import TestCase, EvaluationResult
from .base import BaseValidator


class AccuracyValidator(BaseValidator):
    \"\"\"Valida a precisão das respostas\"\"\"
    
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        \"\"\"Valida precisão comparando com resposta esperada\"\"\"
        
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
"""
    
    with open("src/python/ai_eval/sdk/validators/accuracy.py", "w") as f:
        f.write(accuracy_validator)
    
    # Consistency validator
    consistency_validator = """\"\"\"
Consistency Validator - Valida consistência com contexto
\"\"\"

from typing import Optional
from ..models import TestCase, EvaluationResult
from .base import BaseValidator


class ConsistencyValidator(BaseValidator):
    \"\"\"Valida consistência da resposta com o contexto\"\"\"
    
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        \"\"\"Valida consistência com contexto\"\"\"
        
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
"""
    
    with open("src/python/ai_eval/sdk/validators/consistency.py", "w") as f:
        f.write(consistency_validator)
    
    # Validation engine
    engine = """\"\"\"
Validation Engine - Motor de validação que combina múltiplos validadores
\"\"\"

from typing import List, Optional
from ..models import TestCase, EvaluationResult
from .base import BaseValidator
from .accuracy import AccuracyValidator
from .consistency import ConsistencyValidator


class ValidationEngine:
    \"\"\"Motor de validação que combina múltiplos validadores\"\"\"
    
    def __init__(self, validators: Optional[List[BaseValidator]] = None):
        \"\"\"
        Inicializa o motor de validação
        
        Args:
            validators: Lista de validadores (usa padrão se None)
        \"\"\"
        if validators is None:
            self.validators = [
                AccuracyValidator(),
                ConsistencyValidator(),
            ]
        else:
            self.validators = validators
    
    def validate(self, test_case: TestCase, answer: str) -> EvaluationResult:
        \"\"\"
        Valida usando todos os validadores e combina resultados
        
        Args:
            test_case: Caso de teste
            answer: Resposta a validar
            
        Returns:
            EvaluationResult combinado
        \"\"\"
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
        \"\"\"Adiciona um validador\"\"\"
        self.validators.append(validator)
    
    def remove_validator(self, validator_type: type):
        \"\"\"Remove validadores de um tipo específico\"\"\"
        self.validators = [v for v in self.validators if not isinstance(v, validator_type)]
"""
    
    with open("src/python/ai_eval/sdk/validators/engine.py", "w") as f:
        f.write(engine)
    
    print("✅ Sistema de validadores criado\n")

def create_reporting():
    """Cria o sistema de relatórios"""
    
    print("🔧 Criando sistema de relatórios...")
    
    reporting_init = """\"\"\"
Reporting System - Sistema de geração de relatórios
\"\"\"

from .generator import ReportGenerator

__all__ = ['ReportGenerator']
"""
    
    with open("src/python/ai_eval/sdk/reporting/__init__.py", "w") as f:
        f.write(reporting_init)
    
    # Report generator
    generator = """\"\"\"
Report Generator - Gerador de relatórios
\"\"\"

from typing import List
from datetime import datetime
import json

from ..models import EvaluationResult, Metrics


class ReportGenerator:
    \"\"\"Gerador de relatórios em múltiplos formatos\"\"\"
    
    def __init__(self, results: List[EvaluationResult], metrics: Metrics):
        self.results = results
        self.metrics = metrics
    
    def generate(self, format: str = "text") -> str:
        \"\"\"
        Gera relatório no formato especificado
        
        Args:
            format: Formato do relatório (text, json, html)
            
        Returns:
            Relatório como string
        \"\"\"
        if format == "text":
            return self._generate_text()
        elif format == "json":
            return self._generate_json()
        elif format == "html":
            return self._generate_html()
        else:
            raise ValueError(f"Formato não suportado: {format}")
    
    def _generate_text(self) -> str:
        \"\"\"Gera relatório em texto\"\"\"
        lines = [
            "=" * 60,
            "RELATÓRIO DE AVALIAÇÃO",
            "=" * 60,
            f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Total de avaliações: {len(self.results)}",
            "",
            "MÉTRICAS",
            "-" * 60,
            f"  Accuracy: {self.metrics.accuracy:.2%}",
            f"  Precision: {self.metrics.precision:.2%}",
            f"  Recall: {self.metrics.recall:.2%}",
            f"  F1-Score: {self.metrics.f1_score:.2%}",
            "",
            "RESULTADOS DETALHADOS",
            "-" * 60,
        ]
        
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if r.failed)
        
        lines.append(f"  ✅ Passou: {passed}")
        lines.append(f"  ❌ Falhou: {failed}")
        lines.append(f"  ⚠️  Aviso: {len(self.results) - passed - failed}")
        lines.append("")
        
        # Primeiros 5 resultados
        for i, result in enumerate(self.results[:5], 1):
            lines.append(f"  {i}. [{result.verdict}] ID: {result.test_case_id}")
            lines.append(f"     Confiança: {result.confidence:.2%}")
            if result.issues:
                lines.append(f"     Issues: {', '.join(result.issues)}")
            lines.append("")
        
        if len(self.results) > 5:
            lines.append(f"  ... e mais {len(self.results) - 5} resultados")
        
        lines.append("=" * 60)
        
        return "\\n".join(lines)
    
    def _generate_json(self) -> str:
        \"\"\"Gera relatório em JSON\"\"\"
        data = {
            'generated_at': datetime.now().isoformat(),
            'metrics': self.metrics.to_dict(),
            'results': [r.to_dict() for r in self.results],
        }
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    def _generate_html(self) -> str:
        \"\"\"Gera relatório em HTML\"\"\"
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if r.failed)
        
        html = f\"\"\"<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Relatório de Avaliação</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; }}
        .metrics {{ background: #f5f5f5; padding: 20px; border-radius: 8px; }}
        .result {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 4px; }}
        .PASS {{ border-left: 4px solid #4CAF50; }}
        .FAIL {{ border-left: 4px solid #f44336; }}
        .WARNING {{ border-left: 4px solid #ff9800; }}
    </style>
</head>
<body>
    <h1>📊 Relatório de Avaliação</h1>
    <p><strong>Data:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="metrics">
        <h2>Métricas</h2>
        <p><strong>Total:</strong> {len(self.results)} avaliações</p>
        <p><strong>✅ Passou:</strong> {passed}</p>
        <p><strong>❌ Falhou:</strong> {failed}</p>
        <p><strong>Accuracy:</strong> {self.metrics.accuracy:.2%}</p>
    </div>
    
    <h2>Resultados</h2>
\"\"\"
        
        for result in self.results:
            html += f\"\"\"
    <div class="result {result.verdict}">
        <h3>[{result.verdict}] {result.test_case_id}</h3>
        <p><strong>Confiança:</strong> {result.confidence:.2%}</p>
        <p><strong>Explicação:</strong> {result.explanation}</p>
        {\"<p><strong>Issues:</strong> \" + \", \".join(result.issues) + \"</p>\" if result.issues else \"\"}
    </div>
\"\"\"
        
        html += \"\"\"
</body>
</html>
\"\"\"
        return html
"""
    
    with open("src/python/ai_eval/sdk/reporting/generator.py", "w") as f:
        f.write(generator)
    
    print("✅ Sistema de relatórios criado\n")

if __name__ == "__main__":
    create_directory_structure()
    create_sdk_core()
    create_sdk_evaluator()
    create_validators()
    create_reporting()
    print("\\n🎉 Fase 1 completa: SDK para developers criado!")
