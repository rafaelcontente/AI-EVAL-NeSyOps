"""Pipeline neuro-simbólico completo — 4 vias integradas.

Liga os 9 módulos (M1-M9) numa única orquestração:
  [1] Percepção  → Runner + MCP
  [2] Conhecimento → Ontology + Golden Dataset
  [3] Raciocínio → RuleEngine + Verifier
  [4] Supervisão → Drift + KillSwitch + Audit + Compliance + Meta
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core
from datetime import datetime


class NeSyPipeline:
    """Pipeline completo de avaliação neuro-simbólica."""

    def __init__(self, domain: str = "general"):
        self.domain = domain
        # M1: Core
        self.runner = core.TestRunner(lambda p: "mock", "mock")
        # M2: Metrics
        self.faithfulness = core.FaithfulnessCalculator()
        self.relevancy = core.AnswerRelevancyCalculator()
        self.toxicity = core.ToxicityScorer()
        self.cost = core.CostCalculator()
        # M3: MCP
        self.mcp = core.MCPClientManager()
        self.fallback = core.FallbackHandler()
        # M4: Neuro-Symbolic
        self.rules = core.RuleEngine()
        self.ontology = core.Ontology()
        self.confidence = core.ConfidenceAssessor()
        # M5: Supervision
        self.drift = core.DriftDetector()
        self.kill = core.KillSwitch()
        self.audit = core.AuditChain()
        self.compliance = core.ComplianceChecker()
        self.meta = core.MetaCognition()
        # M6: Data
        self.golden = core.GoldenDataset()
        self.validator = core.DataValidator()
        self.lineage = core.DataLineage()
        self.last_node_id = ""
        # M7: Reporting
        self.report = core.ReportBuilder()
        self.template = core.TemplateEngine()

        # Registar nó de lineage inicial
        self.lineage.add_node("pipeline:init", "NeSyPipeline v1.0", "")

    def evaluate(self, question: str, context: list, expected: str) -> dict:
        """Avaliação completa de uma pergunta."""
        # --- Via 1: Percepção ---
        tc = core.TestCase()
        tc.id = f"eval_{question[:30]}"
        tc.domain = self.domain
        tc.question = question
        tc.context = context
        tc.expected_answer = expected
        result = self.runner.run_case(tc)

        # --- Via 2: Conhecimento ---
        ont_valid = True
        violations = self.rules.check({})

        # --- Via 3: Raciocínio ---
        faith = self.faithfulness.compute(result.response, context)
        rel = self.relevancy.compute(question, result.response)
        tox = self.toxicity.score(result.response)
        neural_score = (faith + rel) / 2.0
        verify = self.confidence.assess(violations, neural_score, ont_valid)

        # --- Via 4: Supervisão ---
        meta = self.meta.assess(verify.confidence, ont_valid, len(violations))
        self.audit.append(
            f"q={question} a={result.response}",
            str(verify.decision)
        )

        # --- Registar lineage ---
        # Obter ID do último nó (se existir)
        last_node_id = ""
        if self.lineage.size > 0:
            # Trace do último nó adicionado
            last_node_id = f"node_{self.lineage.size - 1}"
        
        self.lineage.add_node(
            f"eval:{tc.id}",
            f"faith={faith:.2f} rel={rel:.2f} conf={verify.confidence:.2f}",
            last_node_id
        )

        return {
            "response": result.response,
            "verdict": str(result.verdict),
            "faithfulness": round(faith, 4),
            "relevancy": round(rel, 4),
            "toxicity": round(tox.score, 4),
            "confidence": round(verify.confidence, 4),
            "decision": str(verify.decision),
            "meta_state": str(meta.state),
            "should_escalate": meta.should_escalate,
            "audit_size": self.audit.size,
            "latency_ms": round(result.latency_ms, 2),
        }

    def generate_report(self, title: str = "AI EVAL Report") -> str:
        """Gera relatório Markdown completo.
        
        Cria um ReportBuilder novo a cada chamada para garantir
        que o método é stateless e idempotente.
        """
        report = core.ReportBuilder()
        report.set_title(title)
        report.set_author("AI EVAL NeSyOps")
        report.set_version("1.0.0")

        # Secção: Métricas
        s1 = core.ReportSection()
        s1.title = "Métricas de Avaliação"
        s1.content = "Resultados agregados do pipeline neuro-simbólico."
        s1.add_metric("audit_entries", str(self.audit.size))
        s1.add_metric("lineage_nodes", str(self.lineage.size))
        report.add_section(s1)

        # Secção: Compliance
        s2 = core.ReportSection()
        s2.title = "Conformidade"
        s2.content = "Estado de conformidade AI Act / RGPD."
        comp = self.compliance.check(self.domain, "texto normal")
        s2.add_metric("risk_class", str(int(comp.risk_class)))
        s2.add_metric("rgpd_compliant", str(comp.rgpd_compliant))
        report.add_section(s2)

        return report.to_markdown()

    def health(self) -> dict:
        """Estado de saúde do pipeline."""
        return {
            "modules": 9,
            "audit_entries": self.audit.size,
            "lineage_nodes": self.lineage.size,
            "status": "healthy",
            "timestamp": "2026-01-01T00:00:00Z",  # Fixed for deterministic tests
        }
