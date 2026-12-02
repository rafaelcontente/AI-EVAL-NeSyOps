"""
Report Generator - Gerador de relatórios
"""

from typing import List
from datetime import datetime
import json

from ..models import EvaluationResult, Metrics


class ReportGenerator:
    """Gerador de relatórios em múltiplos formatos"""
    
    def __init__(self, results: List[EvaluationResult], metrics: Metrics):
        self.results = results
        self.metrics = metrics
    
    def generate(self, format: str = "text") -> str:
        """
        Gera relatório no formato especificado
        
        Args:
            format: Formato do relatório (text, json, html)
            
        Returns:
            Relatório como string
        """
        if format == "text":
            return self._generate_text()
        elif format == "json":
            return self._generate_json()
        elif format == "html":
            return self._generate_html()
        else:
            raise ValueError(f"Formato não suportado: {format}")
    
    def _generate_text(self) -> str:
        """Gera relatório em texto"""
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
        
        return "\n".join(lines)
    
    def _generate_json(self) -> str:
        """Gera relatório em JSON"""
        data = {
            'generated_at': datetime.now().isoformat(),
            'metrics': self.metrics.to_dict(),
            'results': [r.to_dict() for r in self.results],
        }
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    def _generate_html(self) -> str:
        """Gera relatório em HTML"""
        passed = sum(1 for r in self.results if r.passed)
        failed = sum(1 for r in self.results if r.failed)
        
        html = f"""<!DOCTYPE html>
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
"""
        
        for result in self.results:
            html += f"""
    <div class="result {result.verdict}">
        <h3>[{result.verdict}] {result.test_case_id}</h3>
        <p><strong>Confiança:</strong> {result.confidence:.2%}</p>
        <p><strong>Explicação:</strong> {result.explanation}</p>
        {"<p><strong>Issues:</strong> " + ", ".join(result.issues) + "</p>" if result.issues else ""}
    </div>
"""
        
        html += """
</body>
</html>
"""
        return html
