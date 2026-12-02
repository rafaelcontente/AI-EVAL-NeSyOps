"""
TestCase - Modelo para casos de teste
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class TestCase:
    """Representa um caso de teste"""
    
    id: str
    question: str
    expected_answer: Optional[str] = None
    context: List[str] = field(default_factory=list)
    domain: str = "general"
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        """Converte para dicionário"""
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
        """Cria a partir de dicionário"""
        return cls(
            id=data['id'],
            question=data['question'],
            expected_answer=data.get('expected_answer'),
            context=data.get('context', []),
            domain=data.get('domain', 'general'),
            metadata=data.get('metadata', {}),
        )
