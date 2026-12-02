#!/usr/bin/env python3
"""Executa todas as baterias de testes e gera relatório consolidado.

Uso:
    python3 examples/run_all_batteries.py [--verbose]
"""
import sys
import os
import importlib
import time

_tests_dir = os.path.join(os.path.dirname(__file__), "..", "tests", "python")
sys.path.insert(0, os.path.abspath(_tests_dir))

_build_dir = os.path.join(os.path.dirname(__file__), "..", "build")
sys.path.insert(0, os.path.abspath(_build_dir))

# Todas as baterias
BATTERIES = [
    # Entrada e dados (9 testes)
    ("B1", "Qualidade de dados", "test_battery_b1_data_quality", "test_data_batteries"),
    ("B1b", "Deteção de corrupção", "test_battery_b1b_corruption_detection", "test_data_batteries"),
    ("B2", "Validação de schema", "test_battery_b2_schema_validation", "test_data_batteries"),
    ("B3", "Outliers", "test_battery_b3_outliers", "test_data_batteries"),
    ("B4", "Cobertura", "test_battery_b4_coverage", "test_data_batteries"),
    ("B5", "Data drift", "test_battery_b5_drift", "test_data_batteries"),
    ("B6", "Data leakage", "test_battery_b6_leakage", "test_data_batteries"),
    ("B7", "Provenance", "test_battery_b7_provenance", "test_data_batteries"),
    ("B8", "Grounding", "test_battery_b8_grounding", "test_data_batteries"),
    
    # Representação (9 testes)
    ("R1", "Consistência ontológica", "test_battery_r1_ontological_consistency", "test_representation_batteries"),
    ("R2", "Qualidade do grafo", "test_battery_r2_graph_quality", "test_representation_batteries"),
    ("R3", "Link prediction", "test_battery_r3_link_prediction", "test_representation_batteries"),
    ("R4", "Entity resolution", "test_battery_r4_entity_resolution", "test_representation_batteries"),
    ("R5", "Embeddings", "test_battery_r5_embeddings", "test_representation_batteries"),
    ("R6", "GNNs", "test_battery_r6_gnns", "test_representation_batteries"),
    ("R7", "Temporal consistency", "test_battery_r7_temporal_consistency", "test_representation_batteries"),
    ("R7b", "Deteção de anacronismos", "test_battery_r7b_anacronism_detection", "test_representation_batteries"),
    ("R8", "Multimodal alignment", "test_battery_r8_multimodal_alignment", "test_representation_batteries"),
    
    # Raciocínio (10 testes)
    ("RE1", "Dedução", "test_battery_re1_deduction", "test_reasoning_batteries"),
    ("RE2", "Consistência", "test_battery_re2_consistency", "test_reasoning_batteries"),
    ("RE3", "Multi-hop", "test_battery_re3_multi_hop", "test_reasoning_batteries"),
    ("RE4", "Abdução", "test_battery_re4_abduction", "test_reasoning_batteries"),
    ("RE5", "Probabilístico", "test_battery_re5_probabilistic", "test_reasoning_batteries"),
    ("RE6", "Causalidade", "test_battery_re6_causal", "test_reasoning_batteries"),
    ("RE7", "Temporal", "test_battery_re7_temporal", "test_reasoning_batteries"),
    ("RE8", "Contrafactual", "test_battery_re8_counterfactual", "test_reasoning_batteries"),
    ("RE9", "Explicabilidade", "test_battery_re9_explainability", "test_reasoning_batteries"),
    ("RE10", "Verificação formal", "test_battery_re10_formal_verification", "test_reasoning_batteries"),
    
    # Ação e agentes (9 testes)
    ("A1", "Tool selection", "test_battery_a1_tool_selection", "test_action_batteries"),
    ("A2", "Function calling", "test_battery_a2_function_calling", "test_action_batteries"),
    ("A3", "Program synthesis", "test_battery_a3_program_synthesis", "test_action_batteries"),
    ("A4", "Code verification", "test_battery_a4_code_verification", "test_action_batteries"),
    ("A5", "Robótica", "test_battery_a5_robotics", "test_action_batteries"),
    ("A6", "Agent loop", "test_battery_a6_agent_loop", "test_action_batteries"),
    ("A7", "Multi-agent", "test_battery_a7_multi_agent", "test_action_batteries"),
    ("A8", "Sandboxing", "test_battery_a8_sandboxing", "test_action_batteries"),
    ("A9", "Audit trail", "test_battery_a9_audit_trail", "test_action_batteries"),
    
    # Verificação e fiabilidade (9 testes)
    ("V1", "Propriedades lógicas", "test_battery_v1_logical_properties", "test_verification_batteries"),
    ("V2", "Segurança", "test_battery_v2_safety", "test_verification_batteries"),
    ("V3", "Robustez adversarial", "test_battery_v3_adversarial_robustness", "test_verification_batteries"),
    ("V4", "OOD detection", "test_battery_v4_ood_detection", "test_verification_batteries"),
    ("V5", "Calibração", "test_battery_v5_calibration", "test_verification_batteries"),
    ("V6", "Conformal prediction", "test_battery_v6_conformal_prediction", "test_verification_batteries"),
    ("V7", "Verificação formal", "test_battery_v7_formal_verification", "test_verification_batteries"),
    ("V8", "Runtime verification", "test_battery_v8_runtime_verification", "test_verification_batteries"),
    ("V9", "Reprodutibilidade", "test_battery_v9_reproducibility", "test_verification_batteries"),
    
    # Explicabilidade (8 testes)
    ("E1", "Faithfulness", "test_battery_e1_faithfulness", "test_explainability_batteries"),
    ("E2", "Plausibilidade", "test_battery_e2_plausibility", "test_explainability_batteries"),
    ("E3", "Consistência", "test_battery_e3_consistency", "test_explainability_batteries"),
    ("E4", "Completude", "test_battery_e4_completeness", "test_explainability_batteries"),
    ("E5", "Contrafactuais", "test_battery_e5_counterfactuals", "test_explainability_batteries"),
    ("E6", "Provas", "test_battery_e6_proofs", "test_explainability_batteries"),
    ("E7", "Causalidade", "test_battery_e7_causality", "test_explainability_batteries"),
    ("E8", "Auditabilidade", "test_battery_e8_auditability", "test_explainability_batteries"),
    
    # Interação e interface (8 testes)
    ("I1", "Instruction following", "test_battery_i1_instruction_following", "test_interaction_batteries"),
    ("I2", "Dialogue", "test_battery_i2_dialogue", "test_interaction_batteries"),
    ("I3", "Query generation", "test_battery_i3_query_generation", "test_interaction_batteries"),
    ("I4", "NL explanation", "test_battery_i4_nl_explanation", "test_interaction_batteries"),
    ("I5", "Human-in-the-loop", "test_battery_i5_human_in_the_loop", "test_interaction_batteries"),
    ("I6", "Active learning", "test_battery_i6_active_learning", "test_interaction_batteries"),
    ("I7", "Accessibility", "test_battery_i7_accessibility", "test_interaction_batteries"),
    ("I8", "Multilingual", "test_battery_i8_multilingual", "test_interaction_batteries"),
]

CRITICAL_BATTERIES = {
    "B1", "B2", "B6", "B7",  # Entrada e dados
    "R1", "R7",  # Representação
    "RE1", "RE2",  # Raciocínio
    "A8", "A9",  # Ação e agentes
    "V1", "V2", "V7",  # Verificação
    "E8",  # Explicabilidade
    "I5",  # Interação
}


def run_battery(bid, bname, func_name, module_name):
    try:
        mod = importlib.import_module(module_name)
        fn = getattr(mod, func_name)
        t0 = time.perf_counter()
        fn()
        elapsed = time.perf_counter() - t0
        return {"status": "PASS", "elapsed_ms": round(elapsed * 1000, 2), "error": None}
    except AssertionError as e:
        elapsed = time.perf_counter() - t0
        return {"status": "FAIL", "elapsed_ms": round(elapsed * 1000, 2), "error": str(e)}
    except Exception as e:
        elapsed = time.perf_counter() - t0
        return {"status": "ERROR", "elapsed_ms": round(elapsed * 1000, 2), "error": str(e)}


def main():
    verbose = "--verbose" in sys.argv
    print()
    print("=" * 80)
    print("  BATERIAS DE TESTES — RELATÓRIO CONSOLIDADO")
    print("=" * 80)
    print()

    results = []
    current_module = None
    
    for bid, bname, func, module in BATTERIES:
        # Cabeçalho de secção
        if module != current_module:
            if current_module is not None:
                print()
            module_name = module.replace("test_", "").replace("_batteries", "").title()
            print(f"  [{module_name}]")
            current_module = module
        
        res = run_battery(bid, bname, func, module)
        results.append((bid, bname, res))
        
        tag = "CRIT" if bid in CRITICAL_BATTERIES else "    "
        icon = {"PASS": "✅", "FAIL": "❌", "ERROR": "⚠️"}[res["status"]]
        print(f"    {icon}  {bid:<5} {bname:<25}  {res['elapsed_ms']:>6.1f} ms  {tag}")
        if verbose and res["error"]:
            print(f"           -> {res['error']}")

    print()
    print("-" * 80)

    passed = sum(1 for _, _, r in results if r["status"] == "PASS")
    failed = [bid for bid, _, r in results if r["status"] != "PASS"]
    critical_failed = [bid for bid in failed if bid in CRITICAL_BATTERIES]

    print(f"  Total:  {len(results)} baterias")
    print(f"  Pass:   {passed}/{len(results)}")
    print(f"  Fail:   {len(failed)}  {failed if failed else ''}")
    if critical_failed:
        print(f"  CRÍTICAS falhadas: {critical_failed}")
        print()
        print("  RESULTADO: REPROVADO (violações em baterias críticas)")
        sys.exit(1)
    else:
        print()
        print("  RESULTADO: APROVADO (0 violações críticas)")
        sys.exit(0)


if __name__ == "__main__":
    main()
