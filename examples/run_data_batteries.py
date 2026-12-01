#!/usr/bin/env python3
"""Executa as 8 baterias de Entrada e Dados e gera relatório agregado.

Uso:
    python3 examples/run_data_batteries.py [--verbose]

Output:
    Tabela agregada com status, métricas e critério de aprovação.
"""
import sys, os, time

# Adiciona tests/python ao path para importar test_data_batteries
_tests_dir = os.path.join(os.path.dirname(__file__), "..", "tests", "python")
sys.path.insert(0, os.path.abspath(_tests_dir))

# Adiciona build ao path para importar _ai_eval_core
_build_dir = os.path.join(os.path.dirname(__file__), "..", "build")
sys.path.insert(0, os.path.abspath(_build_dir))

BATTERIES = [
    ("B1", "Qualidade de dados",         "test_battery_b1_data_quality"),
    ("B1b","Deteção de corrupção",       "test_battery_b1b_corruption_detection"),
    ("B2", "Validação de schema",        "test_battery_b2_schema_validation"),
    ("B3", "Deteção de outliers",        "test_battery_b3_outliers"),
    ("B4", "Cobertura de dados",         "test_battery_b4_coverage"),
    ("B5", "Data drift",                 "test_battery_b5_drift"),
    ("B6", "Data leakage",               "test_battery_b6_leakage"),
    ("B7", "Provenance",                 "test_battery_b7_provenance"),
    ("B8", "Qualidade de extração",      "test_battery_b8_grounding"),
]

CRITICAL_BATTERIES = {"B1", "B2", "B6", "B7"}


def run_battery(name, func_name):
    import test_data_batteries as mod
    fn = getattr(mod, func_name)
    t0 = time.perf_counter()
    try:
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
    print("=" * 78)
    print("  BATERIAS DE TESTES — ENTRADA E DADOS")
    print("=" * 78)
    print()

    results = []
    for bid, bname, func in BATTERIES:
        res = run_battery(bid, func)
        results.append((bid, bname, res))
        tag = "CRIT" if bid in CRITICAL_BATTERIES else "    "
        icon = {"PASS": "[PASS]", "FAIL": "[FAIL]", "ERROR": "[ERR!]"}[res["status"]]
        print(f"  {icon}  {bid}  {bname:<32}  {res['elapsed_ms']:>6.1f} ms  {tag}")
        if verbose and res["error"]:
            print(f"         -> {res['error']}")

    print()
    print("-" * 78)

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
