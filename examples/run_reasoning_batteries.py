#!/usr/bin/env python3
"""Executa as 10 baterias de Raciocínio e gera relatório agregado.

Uso:
    python3 examples/run_reasoning_batteries.py [--verbose]
"""
import sys, os, time

_tests_dir = os.path.join(os.path.dirname(__file__), "..", "tests", "python")
sys.path.insert(0, os.path.abspath(_tests_dir))

_build_dir = os.path.join(os.path.dirname(__file__), "..", "build")
sys.path.insert(0, os.path.abspath(_build_dir))

BATTERIES = [
    ("RE1", "Dedução", "test_battery_re1_deduction", "test_reasoning_batteries"),
    ("RE2", "Consistência", "test_battery_re2_consistency", "test_reasoning_batteries"),
    ("RE3", "Multi-hop", "test_battery_re3_multi_hop", "test_reasoning_batteries"),
    ("RE4", "Abdução", "test_battery_re4_abduction", "test_reasoning_batteries"),
    ("RE5", "Probabilístico", "test_battery_re5_probabilistic", "test_reasoning_batteries"),
    ("RE6", "Causalidade", "test_battery_re6_causal", "test_reasoning_batteries"),
    ("RE7", "Temporal reasoning", "test_battery_re7_temporal_reasoning", "test_reasoning_batteries"),
    ("RE8", "Contrafactual", "test_battery_re8_counterfactual", "test_reasoning_batteries"),
    ("RE9", "Explicabilidade", "test_battery_re9_explainability", "test_reasoning_batteries"),
    ("RE10", "Verificação formal", "test_battery_re10_formal_verification", "test_reasoning_batteries"),
]

CRITICAL_BATTERIES = {"RE1", "RE2"}


def run_battery(bid, bname, func_name, module_name):
    import importlib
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
    print("  BATERIAS DE TESTES — RACIOCÍNIO")
    print("=" * 80)
    print()

    results = []
    
    for bid, bname, func, module in BATTERIES:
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
