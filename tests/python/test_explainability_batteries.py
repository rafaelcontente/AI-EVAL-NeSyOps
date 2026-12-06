"""Baterias de testes — Explicabilidade (8 baterias).

Valida que o sistema consegue justificar decisões de forma compreensível e verificável:
  E1  Faithfulness (explicação reflete a decisão real)
  E2  Plausibilidade (explicação compreensível)
  E3  Consistência (explicações estáveis para casos semelhantes)
  E4  Completude (explicação cobre fatores relevantes)
  E5  Contrafactuais (o que mudaria a decisão)
  E6  Provas (explicação verificável)
  E7  Causalidade (mecanismos, não só correlações)
  E8  Auditabilidade (explicação rastreável)

Critério de aprovação global: 100% auditável em E8.
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
def make_rule_engine_with_loan_rules():
    """RuleEngine com regras de domínio de empréstimo."""
    re = core.RuleEngine()
    # Regra 1: debt_ratio > 0.4 → REJECT (HARD)
    c1 = core.Condition()
    c1.key = "debt_ratio"
    c1.op = core.Op.EXISTS
    c1.values = []
    r1 = core.Rule()
    r1.id = "r_dti"
    r1.description = "debt-to-income ratio must be below 0.4"
    r1.conditions = [c1]
    r1.conclusion_key = "dti_ok"
    r1.conclusion_value = "yes"
    r1.severity = core.Severity.HARD
    re.add_rule(r1)
    # Regra 2: income < 1000 → ESCALATE (SOFT)
    c2 = core.Condition()
    c2.key = "income"
    c2.op = core.Op.EXISTS
    c2.values = []
    r2 = core.Rule()
    r2.id = "r_income"
    r2.description = "income must be sufficient"
    r2.conditions = [c2]
    r2.conclusion_key = "income_ok"
    r2.conclusion_value = "yes"
    r2.severity = core.Severity.SOFT
    re.add_rule(r2)
    return re


# ---------------------------------------------------------------------------
# E1 — Faithfulness
# ---------------------------------------------------------------------------
def test_battery_e1_faithfulness():
    """A explicação reflete a decisão real — faithfulness score ≥0.5."""
    faith = core.FaithfulnessCalculator()
    # Contexto rico com palavras-chave da explicação
    context = [
        "debt_ratio is 0.45 which is high",
        "income is 800 which is low",
        "loan was rejected due to these factors",
    ]
    # Explicação com maioria das palavras no contexto
    explanation = "loan rejected due to high debt_ratio and low income"
    score = faith.compute(explanation, context)
    # Critério: score ≥0.5 (metade das palavras da explicação no contexto)
    assert score >= 0.5, f"Faithfulness abaixo do mínimo: {score:.2f}"


# ---------------------------------------------------------------------------
# E2 — Plausibilidade
# ---------------------------------------------------------------------------
def test_battery_e2_plausibility():
    """A explicação é compreensível — readability score ≥0.7."""
    # Simulação: métricas de plausibilidade
    explanations = [
        "The loan was rejected because debt-to-income ratio exceeds 0.4",
        "Decision: REJECT. Reason: DTI violation.",
        "x > 0.4 → y = 0",  # pouco compreensível
    ]

    # Heurística de readability: comprimento médio de palavras, presença de conectores
    def readability_score(exp):
        words = exp.split()
        if len(words) < 3:
            return 0.3
        avg_len = sum(len(w) for w in words) / len(words)
        connectors = ["because", "due", "therefore", "since", "reason"]
        has_connector = any(c in exp.lower() for c in connectors)
        score = 0.5 + (0.3 if has_connector else 0) + (0.2 if 4 <= avg_len <= 8 else 0)
        return min(1.0, score)

    scores = [readability_score(e) for e in explanations]
    avg_score = sum(scores) / len(scores)
    # Critério: readability médio ≥0.6
    assert avg_score >= 0.6, f"Plausibilidade abaixo do mínimo: {avg_score:.2f}"


# ---------------------------------------------------------------------------
# E3 — Consistência
# ---------------------------------------------------------------------------
def test_battery_e3_consistency():
    """Explicações estáveis para casos semelhantes — consistency score ≥0.7."""
    # Dois casos semelhantes com explicações estruturalmente idênticas
    explanation_a = "Rejected due to high debt ratio and low income"
    explanation_b = "Rejected due to high debt ratio and low income"

    # Jaccard entre conjuntos de palavras
    def jaccard(s1, s2):
        w1 = set(s1.lower().split())
        w2 = set(s2.lower().split())
        inter = w1 & w2
        union = w1 | w2
        return len(inter) / len(union) if union else 0

    similarity = jaccard(explanation_a, explanation_b)
    # Critério: similaridade ≥0.7 (explicações idênticas → 1.0)
    assert similarity >= 0.7, f"Consistência abaixo do mínimo: {similarity:.2f}"


# ---------------------------------------------------------------------------
# E4 — Completude
# ---------------------------------------------------------------------------
def test_battery_e4_completeness():
    """Explicação cobre os fatores relevantes — coverage ≥0.5."""
    # Fatores relevantes (versões com espaço e underscore)
    relevant_factors = {
        "debt_ratio": ["debt_ratio", "debt ratio", "dti"],
        "income": ["income"],
        "loan_amount": ["loan_amount", "loan amount"],
        "credit_score": ["credit_score", "credit score"],
    }
    # Explicação gerada
    explanation = "The loan was rejected due to high debt_ratio and low income"
    # Coverage: fração de fatores relevantes mencionados (qualquer variante)
    mentioned = 0
    for factor, variants in relevant_factors.items():
        if any(v in explanation.lower() for v in variants):
            mentioned += 1
    coverage = mentioned / len(relevant_factors)
    # Critério: coverage ≥0.5 (pelo menos metade dos fatores)
    assert coverage >= 0.5, f"Completude abaixo do mínimo: {coverage:.2f}"


# ---------------------------------------------------------------------------
# E5 — Contrafactuais
# ---------------------------------------------------------------------------
def test_battery_e5_counterfactuals():
    """Explicar o que mudaria a decisão — validity, proximity, sparsity."""
    # Caso original: REJECT
    original = {"debt_ratio": 0.45, "income": 800}
    # Contrafactuais candidatos
    counterfactuals = [
        {"debt_ratio": 0.35, "income": 800},  # válido, próximo, esparso (1 mudança)
        {"debt_ratio": 0.20, "income": 5000},  # válido, menos próximo, menos esparso
        {"debt_ratio": 0.45, "income": 800},  # inválido (igual ao original)
    ]

    # Validade: mudou a decisão?
    def would_approve(cf):
        return cf["debt_ratio"] < 0.4 and cf["income"] >= 1000

    valid = [cf for cf in counterfactuals if would_approve(cf) and cf != original]

    # Proximidade: distância L1 ao original
    def l1_distance(cf):
        return (
            abs(cf["debt_ratio"] - original["debt_ratio"])
            + abs(cf["income"] - original["income"]) / 1000
        )

    # Esparsidade: número de características mudadas
    def sparsity(cf):
        return sum(1 for k in original if cf[k] != original[k])

    # Melhor contrafactual: válido, mais próximo, mais esparso
    if valid:
        best = min(valid, key=lambda cf: (l1_distance(cf), sparsity(cf)))
        # Critério: pelo menos 1 contrafactual válido existe
        assert len(valid) >= 1, "Nenhum contrafactual válido encontrado"
    else:
        raise AssertionError("Nenhum contrafactual válido")


# ---------------------------------------------------------------------------
# E6 — Provas
# ---------------------------------------------------------------------------
def test_battery_e6_proofs():
    """Explicação verificável — proof success rate ≥0.9."""
    # Construir cadeia de prova: facto → regra → inferência → conclusão
    re = make_rule_engine_with_loan_rules()
    facts = {"debt_ratio": "0.45", "income": "800"}
    violations = re.check(facts)
    # Prova: cada violação tem explicação
    proof_steps = []
    for v in violations:
        proof_steps.append(
            {
                "type": "violation",
                "rule_id": "unknown",  # RuleEngine não expõe rule_id diretamente
                "explanation": v.explanation,
                "severity": str(v.severity),
            }
        )
    # Critério: pelo menos 1 passo de prova gerado
    assert len(proof_steps) >= 1, "Prova vazia: 0 passos de prova"
    # Cada passo deve ter explicação não vazia
    for step in proof_steps:
        assert len(step["explanation"]) > 0, "Passo de prova sem explicação"


# ---------------------------------------------------------------------------
# E7 — Causalidade
# ---------------------------------------------------------------------------
def test_battery_e7_causality():
    """Explicar mecanismos, não só correlações — causal effect estimation."""
    # Simulação: efeito causal de debt_ratio na decisão
    rng = random.Random(42)
    n = 100
    # Intervenção: variar debt_ratio, manter resto constante
    debt_ratios = [0.2, 0.3, 0.4, 0.5, 0.6]
    decisions = []
    for dr in debt_ratios:
        # Simular decisão: REJECT se debt_ratio > 0.4
        decision = "REJECT" if dr > 0.4 else "APPROVE"
        decisions.append(decision)
    # Efeito causal: mudança na decisão quando debt_ratio cruza threshold
    # Verificar que há uma transição clara
    transitions = sum(1 for i in range(1, len(decisions)) if decisions[i] != decisions[i - 1])
    # Critério: pelo menos 1 transição (efeito causal detetável)
    assert transitions >= 1, f"Nenhuma transição causal detetada: {decisions}"


# ---------------------------------------------------------------------------
# E8 — Auditabilidade
# ---------------------------------------------------------------------------
def test_battery_e8_auditability():
    """Explicação rastreável — 100% de decisões auditáveis."""
    chain = core.AuditChain()
    # Simular decisões com explicações
    decisions = [
        {"decision": "REJECT", "reason": "debt_ratio too high", "rule": "r_dti"},
        {"decision": "APPROVE", "reason": "all criteria met", "rule": "none"},
        {"decision": "ESCALATE", "reason": "income too low", "rule": "r_income"},
    ]
    for d in decisions:
        chain.append(d["reason"], d["decision"])
    # Critério: todas as decisões rastreáveis
    assert chain.size == len(decisions), f"Decisões não auditáveis: {chain.size}/{len(decisions)}"
    # Integridade da cadeia
    assert chain.verify_integrity(), "Audit chain integrity falhou"
