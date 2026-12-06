"""Baterias de testes — Entrada e Dados (9 baterias).

Cada bateria corresponde a uma linha da matriz de validação:
  B1   Qualidade de dados (dados limpos → 0 falsos positivos)
  B1b  Deteção de corrupção (dados corrompidos → detetados)
  B2   Validação de schema
  B3   Deteção de outliers
  B4   Cobertura de dados
  B5   Data drift
  B6   Data leakage
  B7   Provenance (lineage)
  B8   Qualidade de extração (grounding)

Critério de aprovação global: 0 violações críticas em B1, B2, B6, B7.
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../build"))
import _ai_eval_core as core


# ---------------------------------------------------------------------------
# Fixtures sintéticos (seed fixo para reprodutibilidade)
# ---------------------------------------------------------------------------
def make_loan_records(n=200, seed=42):
    """Gera N registos de empréstimo sintéticos (LIMPOS)."""
    rng = random.Random(seed)
    records = []
    for i in range(n):
        records.append(
            {
                "id": f"LOAN-{i:05d}",
                "applicant_age": rng.randint(18, 75),
                "income_eur": round(rng.gauss(2500, 800), 2),
                "debt_ratio": round(rng.uniform(0.0, 0.6), 3),
                "region": rng.choice(["Norte", "Centro", "Sul", "Lisboa", "Algarve"]),
                "loan_amount_eur": round(rng.gauss(15000, 5000), 2),
                "interest_rate": round(rng.uniform(0.03, 0.12), 4),
                "decision": rng.choice(["APPROVE", "REJECT", "ESCALATE"]),
                "timestamp": f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
            }
        )
    return records


def make_records_with_issues(n=200, seed=42):
    """Versão corrompida: nulos, duplicados, outliers, leakage."""
    rng = random.Random(seed)
    records = make_loan_records(n, seed)
    # Injeta problemas
    records[5]["income_eur"] = None  # nulo
    records[10]["applicant_age"] = -5  # outlier físico
    records[15]["debt_ratio"] = 9.9  # outlier lógico (>1)
    records[20] = dict(records[0])  # duplicado exato
    records[25]["timestamp"] = "2020-01-01"  # leakage temporal (fora do range)
    records[30]["region"] = None  # nulo em campo crítico
    return records


# ---------------------------------------------------------------------------
# B1 — Qualidade de dados (dados LIMPOS → 0 violações)
# ---------------------------------------------------------------------------
def test_battery_b1_data_quality():
    """Nulos, duplicados, formatos, intervalos — dados limpos devem passar."""
    records = make_loan_records(200, seed=42)
    nulls = [r for r in records if r.get("income_eur") is None or r.get("region") is None]
    duplicates = []
    seen = set()
    for r in records:
        key = (r["id"], r["income_eur"], r["region"])
        if key in seen:
            duplicates.append(r)
        seen.add(key)
    # Critério: 0 nulos em campos críticos, 0 duplicados
    assert len(nulls) == 0, f"Violação crítica: {len(nulls)} nulos em dados limpos"
    assert len(duplicates) == 0, f"Violação crítica: {len(duplicates)} duplicados em dados limpos"


# ---------------------------------------------------------------------------
# B1b — Deteção de corrupção (dados CORROMPIDOS → problemas detetados)
# ---------------------------------------------------------------------------
def test_battery_b1b_corruption_detection():
    """B1b: deteção de problemas em dados corrompidos (não-crítica, apenas informativa)."""
    records = make_records_with_issues(200, seed=42)
    nulls = [r for r in records if r.get("income_eur") is None or r.get("region") is None]
    duplicates = []
    seen = set()
    for r in records:
        key = (r["id"], r["income_eur"], r["region"])
        if key in seen:
            duplicates.append(r)
        seen.add(key)
    # Verifica que os problemas injetados são detetáveis
    assert len(nulls) >= 2, f"Deteção falhou: apenas {len(nulls)} nulos encontrados"
    assert len(duplicates) >= 1, f"Deteção falhou: apenas {len(duplicates)} duplicados encontrados"


# ---------------------------------------------------------------------------
# B2 — Validação de schema
# ---------------------------------------------------------------------------
def test_battery_b2_schema_validation():
    """Estrutura, tipos, obrigatoriedade."""
    records = make_loan_records(100, seed=42)
    required_fields = {"id", "applicant_age", "income_eur", "debt_ratio", "region", "decision"}
    violations = 0
    for r in records:
        missing = required_fields - set(r.keys())
        if missing:
            violations += 1
        # Tipos
        if not isinstance(r.get("applicant_age"), int):
            violations += 1
        if not isinstance(r.get("income_eur"), (int, float)):
            violations += 1
    # Critério: 100% de conformidade nos campos críticos
    assert violations == 0, f"Violações de schema: {violations}"


# ---------------------------------------------------------------------------
# B3 — Deteção de outliers
# ---------------------------------------------------------------------------
def test_battery_b3_outliers():
    """Valores impossíveis ou anómalos."""
    records = make_records_with_issues(200, seed=42)
    outliers = []
    for r in records:
        age = r.get("applicant_age")
        debt = r.get("debt_ratio")
        if age is not None and (age < 18 or age > 100):
            outliers.append(("age", r["id"], age))
        if debt is not None and (debt < 0 or debt > 1):
            outliers.append(("debt_ratio", r["id"], debt))
    # Critério: outliers detectados (pelo menos os injetados)
    assert len(outliers) >= 2, f"Outliers não detetados: apenas {len(outliers)}"


# ---------------------------------------------------------------------------
# B4 — Cobertura de dados
# ---------------------------------------------------------------------------
def test_battery_b4_coverage():
    """Representatividade de segmentos (regiões)."""
    records = make_loan_records(500, seed=42)
    regions = [r["region"] for r in records]
    coverage = {reg: regions.count(reg) / len(regions) for reg in set(regions)}
    # Critério: nenhuma região crítica com <5% de representação
    min_coverage = min(coverage.values())
    assert min_coverage >= 0.05, f"Região sub-representada: {min_coverage * 100:.1f}%"


# ---------------------------------------------------------------------------
# B5 — Data drift
# ---------------------------------------------------------------------------
def test_battery_b5_drift():
    """Mudança entre baseline e produção."""
    detector = core.DriftDetector(embedding_threshold=0.1, data_threshold=0.2)
    # Baseline: distribuição estável
    baseline_emb = [[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]]
    baseline_vals = [10.0, 20.0, 15.0]
    detector.set_baseline(baseline_emb, baseline_vals)
    # Produção: mesma distribuição → STABLE
    r1 = detector.detect(baseline_emb, baseline_vals)
    assert r1.status == core.DriftStatus.STABLE, f"Esperado STABLE, got {r1.status}"
    # Produção: distribuição muito diferente → CRITICAL
    r2 = detector.detect([[-1.0, 0.0]], [100.0])
    assert r2.status == core.DriftStatus.CRITICAL, f"Esperado CRITICAL, got {r2.status}"


# ---------------------------------------------------------------------------
# B6 — Data leakage
# ---------------------------------------------------------------------------
def test_battery_b6_leakage():
    """Fuga de informação entre treino e teste (sobreposição temporal)."""
    records = make_loan_records(200, seed=42)
    # Divide por timestamp
    train = [r for r in records if r["timestamp"] < "2026-07-01"]
    test = [r for r in records if r["timestamp"] >= "2026-07-01"]
    train_ids = {r["id"] for r in train}
    test_ids = {r["id"] for r in test}
    overlap = train_ids & test_ids
    # Critério: 0 sobreposição de entidades entre treino e teste
    assert len(overlap) == 0, f"Leakage detetado: {len(overlap)} IDs em comum"


# ---------------------------------------------------------------------------
# B7 — Provenance (lineage)
# ---------------------------------------------------------------------------
def test_battery_b7_provenance():
    """Origem e versão dos dados — 100% rastreável."""
    lineage = core.DataLineage()
    root = lineage.add_node("source:loan_db_v2.1", "extract", "")
    mid = lineage.add_node("transform:clean", "normalize", root)
    leaf = lineage.add_node("output:golden_dataset", "load", mid)
    chain = lineage.trace(leaf)
    # Critério: cadeia completa da origem ao destino
    assert len(chain) == 3, f"Cadeia incompleta: {len(chain)} nós"
    assert chain[0].source == "source:loan_db_v2.1", "Origem não rastreável"


# ---------------------------------------------------------------------------
# B8 — Qualidade de extração (grounding)
# ---------------------------------------------------------------------------
def test_battery_b8_grounding():
    """Cada afirmação extraída tem evidência no contexto?"""
    faith = core.FaithfulnessCalculator()
    # Caso 1: resposta totalmente suportada
    score1 = faith.compute("Lisbon is the capital", ["Lisbon is the capital of Portugal"])
    assert score1 >= 0.5, f"Grounding falhou em caso suportado: {score1}"
    # Caso 2: resposta com alucinação
    score2 = faith.compute("Lisbon has 10M people", ["Lisbon is the capital of Portugal"])
    assert score2 < 0.5, f"Grounding não detetou alucinação: {score2}"
