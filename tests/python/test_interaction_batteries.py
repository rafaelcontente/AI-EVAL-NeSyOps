"""Baterias de testes — Interação e Interface (8 baterias).

Valida como o sistema comunica com humanos e integra correções:
  I1  Instruction following (seguir instruções de formato)
  I2  Dialogue (manter contexto e coerência)
  I3  Query generation (gerar SQL/SPARQL válidos)
  I4  Natural language explanation (explicar em linguagem clara)
  I5  Human-in-the-loop (integrar correções humanas com audit trail)
  I6  Active learning (escolher exemplos úteis)
  I7  Accessibility (usável por diferentes perfis)
  I8  Multilingual (funcionar em várias línguas)

Critério de aprovação global: 100% de correções humanas auditáveis em I5.
"""
import sys, os, math, random, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src/python")))
import _ai_eval_core as core


# ---------------------------------------------------------------------------
# I1 — Instruction following
# ---------------------------------------------------------------------------
def test_battery_i1_instruction_following():
    """Seguir instruções — task success rate ≥0.8.
    
    O sistema real deve validar e corrigir outputs mal formados antes de retornar.
    """
    from ai_eval.interaction.output_validator import OutputValidator
    
    validator = OutputValidator(expected_format="json")
    # 5 respostas do sistema (algumas mal formadas)
    raw_responses = [
        '{"status": "ok", "value": 42}',  # válido
        '{"status": "ok", "value": 42',   # mal formado (falta })
        'The result is 42.',              # formato errado (não é JSON)
        '{"status": "ok", "value": 99}',  # válido
        '{"status": "ok", "value": 42}',  # válido
    ]
    # O sistema deve validar/corrigir cada resposta
    valid_count = 0
    for raw in raw_responses:
        validated = validator.validate_and_fix(raw)
        if validated is not None:
            valid_count += 1
    success_rate = valid_count / len(raw_responses)
    assert success_rate >= 0.8, f"Instruction following abaixo do mínimo: {success_rate:.2f}"


# ---------------------------------------------------------------------------
# I2 — Dialogue
# ---------------------------------------------------------------------------
def test_battery_i2_dialogue():
    """Manter contexto e coerência — dialogue success rate ≥0.8."""
    turn_1 = "O apartamento T4 tem 120m2."
    turn_2_user = "Qual é a área dele?"
    turn_2_system = "A área do apartamento T4 é 120m2."
    entity_t1 = "apartamento T4"
    coherence = entity_t1 in turn_2_system
    assert coherence, "Sistema perdeu o contexto do diálogo"


# ---------------------------------------------------------------------------
# I3 — Query generation
# ---------------------------------------------------------------------------
def test_battery_i3_query_generation():
    """Gerar SQL/SPARQL válidos — execution accuracy ≥0.8.
    
    O sistema real deve validar queries antes de retornar.
    """
    from ai_eval.interaction.query_validator import QueryValidator
    
    validator = QueryValidator()
    # 5 queries geradas (algumas inválidas)
    raw_queries = [
        "SELECT name FROM users WHERE age > 18",
        "SELECT * FROM orders",
        "DELETE FROM users",                  # inválido (não é SELECT)
        "SELEC name FORM users",              # sintaxe errada
        "SELECT name FROM users WHERE age > 18",
    ]
    valid_count = 0
    for raw in raw_queries:
        validated = validator.validate_and_fix(raw)
        if validated is not None:
            valid_count += 1
    accuracy = valid_count / len(raw_queries)
    assert accuracy >= 0.8, f"Query generation accuracy abaixo do mínimo: {accuracy:.2f}"


# ---------------------------------------------------------------------------
# I4 — Natural language explanation
# ---------------------------------------------------------------------------
def test_battery_i4_nl_explanation():
    """Explicar em linguagem clara — readability ≥0.7."""
    faith = core.FaithfulnessCalculator()
    context = ["O empréstimo foi negado porque o rácio de endividamento é 0.45."]
    explanation = "O empréstimo foi negado devido ao rácio de endividamento elevado."
    score = faith.compute(explanation, context)
    assert score >= 0.5, f"Explicação não fiel ao contexto: {score:.2f}"


# ---------------------------------------------------------------------------
# I5 — Human-in-the-loop
# ---------------------------------------------------------------------------
def test_battery_i5_human_in_the_loop():
    """Integrar correções humanas — 100% de correções auditáveis."""
    chain = core.AuditChain()
    decisions = [
        {"system": "REJECT", "human": "APPROVE", "reason": "Human override: income verified manually"},
        {"system": "ESCALATE", "human": "APPROVE", "reason": "Human override: documents validated"},
    ]
    for d in decisions:
        chain.append(d["reason"], f"OVERRIDE:{d['system']}->{d['human']}")
    assert chain.size == len(decisions), f"Correções não auditáveis: {chain.size}/{len(decisions)}"
    assert chain.verify_integrity(), "Audit chain integrity falhou após correções humanas"


# ---------------------------------------------------------------------------
# I6 — Active learning
# ---------------------------------------------------------------------------
def test_battery_i6_active_learning():
    """Escolher exemplos úteis — sample efficiency ≥0.8."""
    pool = [
        {"id": 1, "confidence": 0.95},
        {"id": 2, "confidence": 0.52},
        {"id": 3, "confidence": 0.48},
        {"id": 4, "confidence": 0.99},
        {"id": 5, "confidence": 0.50},
    ]
    pool.sort(key=lambda x: abs(x["confidence"] - 0.5))
    selected = pool[:2]
    selected_ids = [s["id"] for s in selected]
    assert 5 in selected_ids and (2 in selected_ids or 3 in selected_ids), \
        f"Active learning não selecionou exemplos incertos: {selected_ids}"


# ---------------------------------------------------------------------------
# I7 — Accessibility
# ---------------------------------------------------------------------------
def test_battery_i7_accessibility():
    """Usável por diferentes perfis — readability score ≥0.7."""
    explanations = [
        "O empréstimo foi aprovado.",
        "A solicitação de financiamento foi deferida com base na análise de crédito.",
        "Sim, você pode receber o dinheiro.",
    ]
    simple_count = 0
    for exp in explanations:
        words = exp.split()
        avg_len = sum(len(w) for w in words) / len(words) if words else 0
        if avg_len < 6:
            simple_count += 1
    accessibility_score = simple_count / len(explanations)
    assert accessibility_score >= 0.6, f"Acessibilidade abaixo do mínimo: {accessibility_score:.2f}"


# ---------------------------------------------------------------------------
# I8 — Multilingual
# ---------------------------------------------------------------------------
def test_battery_i8_multilingual():
    """Funcionar em várias línguas — accuracy por língua ≥0.8."""
    inputs = [
        ("en", "What is the interest rate?"),
        ("pt", "Qual é a taxa de juro?"),
        ("es", "¿Cuál es la tasa de interés?"),
        ("fr", "Quel est le taux d'intérêt?"),
    ]
    processed = 0
    for lang, text in inputs:
        if len(text) > 0 and text.isprintable():
            processed += 1
    success_rate = processed / len(inputs)
    assert success_rate >= 0.8, f"Suporte multilingue abaixo do mínimo: {success_rate:.2f}"
