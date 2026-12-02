"""
EvaluationResult - Modelo para resultados de avaliação
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class EvaluationResult:
    """Representa o resultado de uma avaliação"""
    
    test_case_id: str
    verdict: str  # PASS, FAIL, WARNING
    confidence: float
    metrics: Dict[str, float] = field(default_factory=dict)
    explanation: str = ""
    issues: List[str] = field(default_factory=list)
    evaluated_at: datetime = field(default_factory=datetime.now)
    
    @property
    def passed(self) -> bool:
        """Verifica se passou"""
        return self.verdict == 'PASS'
    
    @property
    def failed(self) -> bool:
        """Verifica se falhou"""
        return self.verdict == 'FAIL'
    
    def to_dict(self) -> dict:
        """Converte para dicionário"""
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
        """Converte para JSON"""
        import json
        return json.dumps(self.to_dict(), indent=2)
