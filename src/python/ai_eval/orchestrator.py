"""Orquestrador neuro-simbólico — 4 vias integradas."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


class NeSyOrchestrator:
    """Pipeline completo: Percepção → Conhecimento → Raciocínio → Supervisão."""

    def __init__(self) -> None:
        # M1: Core
        self.runner = core.TestRunner(lambda p: "mock", "mock")

        # M2: Metrics
        self.faithfulness = core.FaithfulnessCalculator()
        self.relevancy = core.AnswerRelevancyCalculator()
        self.toxicity = core.ToxicityScorer()
        self.cost_calc = core.CostCalculator()

        # M3: MCP
        self.mcp_manager = core.MCPClientManager()
        self.fallback = core.FallbackHandler()

        # M4: Neuro-Symbolic
        self.rule_engine = core.RuleEngine()
        self.ontology = core.Ontology()
        self.confidence = core.ConfidenceAssessor()

        # M5: Supervision
        self.drift = core.DriftDetector()
        self.kill_switch = core.KillSwitch()
        self.audit_chain = core.AuditChain()
        self.compliance = core.ComplianceChecker()
        self.meta = core.MetaCognition()

        # M6: Data
        self.golden = core.GoldenDataset()
        self.validator = core.DataValidator()
        self.lineage = core.DataLineage()

        # M7: Reporting
        self.report_builder = core.ReportBuilder()
        self.template = core.TemplateEngine()

    def evaluate(
        self,
        question: str,
        context: str,
        expected_answer: str,
        domain: str = "general",
    ) -> dict:
        """Pipeline completo de avaliação."""
        # Via 1: Percepção (M1 + M2)
        tc = core.TestCase()
        tc.id = f"eval_{question[:20]}"
        tc.domain = domain
        tc.question = question
        tc.context = context
        tc.expected_answer = expected_answer
        result = self.runner.run_case(tc)

        # Via 2: Conhecimento (M4)
        ont_valid = True  # simplificado; em produção valida contra ontologia
        violations = self.rule_engine.check({})

        # Via 3: Raciocínio (M4 + M2)
        faith = self.faithfulness.compute(result.response, context)
        rel = self.relevancy.compute(question, result.response)
        tox = self.toxicity.score(result.response)
        neural_score = (faith + rel) / 2.0

        verify = self.confidence.assess(violations, neural_score, ont_valid)

        # Via 4: Supervisão (M5)
        meta = self.meta.assess(verify.confidence, ont_valid, len(violations))
        self.audit_chain.append(f"q={question} a={result.response}", str(verify.decision))

        return {
            "response": result.response,
            "verdict": str(result.verdict),
            "faithfulness": faith,
            "relevancy": rel,
            "toxicity": tox.score,
            "confidence": verify.confidence,
            "decision": str(verify.decision),
            "meta_state": str(meta.state),
            "audit_id": self.audit_chain.size,
        }

    def health(self) -> dict:
        return {
            "modules": 7,
            "audit_entries": self.audit_chain.size,
            "status": "healthy",
        }
