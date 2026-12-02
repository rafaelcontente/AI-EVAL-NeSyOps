"""
Metrics - Modelo para métricas de avaliação
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Metrics:
    """Métricas de avaliação"""
    
    accuracy: float = 0.0
    precision: float = 0.0
    recall: float = 0.0
    f1_score: float = 0.0
    custom: Dict[str, float] = field(default_factory=dict)
    
    @property
    def overall_score(self) -> float:
        """Score geral baseado nas métricas"""
        scores = [self.accuracy, self.precision, self.recall, self.f1_score]
        scores.extend(self.custom.values())
        return sum(scores) / len(scores) if scores else 0.0
    
    def to_dict(self) -> dict:
        """Converte para dicionário"""
        return {
            'accuracy': self.accuracy,
            'precision': self.precision,
            'recall': self.recall,
            'f1_score': self.f1_score,
            'custom': self.custom,
            'overall_score': self.overall_score,
        }
