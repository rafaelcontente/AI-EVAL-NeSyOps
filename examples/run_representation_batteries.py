#!/usr/bin/env python3
"""Executa as 8 baterias de Representação e gera relatório agregado.

Uso:
    python3 examples/run_representation_batteries.py [--verbose]
"""
import sys, os, time

_tests_dir = os.path.join(os.path.dirname(__file__), "..", "tests", "python")
sys.path.insert(0, os.path.abspath(_tests_dir))

_build_dir = os.path.join(os.path.dirname(__file__), "..", "build")
sys.path.insert(0, os.path.abspath(_build_dir))

BATTERIES = [
    ("R1", "Consistência ontológica",    "test_battery_r1_ontological_consistency"),
    ("R2", "Qualidade do grafo",         "test_battery_r2_graph_quality"),
    ("R3", "Link prediction",            "test_battery_r3_link_prediction"),
    ("R4", "Entity resolution",          "test_battery_r4_entity_resolution"),
    ("R5", "Embeddings",                 "test_battery_r5_embeddings"),
    ("R6", "GNNs",                       "test_battery_r6_gnns"),
    ("R7", "Temporal consistency",       "test_battery_r7_temporal_consistency"),
    ("R7b","Deteção de anacronismos",     "test_battery_r7b_anacronism_detection"),
    ("R8", "Multimodal alignment",       "test_battery_r8_multimodal_alignment"),
]

CRITICAL_BATTERIES = {"R1", "R7"}


def run_battery(bid, func_name):
    import test_representation_batteries as mod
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
    print("  BATERIAS DE TESTES — REPRESENTAÇÃO")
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
