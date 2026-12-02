#!/usr/bin/env python3
"""Executa as 9 baterias de Ação e Agentes e gera relatório agregado.

Uso:
    python3 examples/run_action_batteries.py [--verbose]
"""
import sys, os, time

_tests_dir = os.path.join(os.path.dirname(__file__), "..", "tests", "python")
sys.path.insert(0, os.path.abspath(_tests_dir))

_build_dir = os.path.join(os.path.dirname(__file__), "..", "build")
sys.path.insert(0, os.path.abspath(_build_dir))

BATTERIES = [
    ("A1",  "Tool use",              "test_battery_a1_tool_use"),
    ("A2",  "Function calling",      "test_battery_a2_function_calling"),
    ("A3",  "Program synthesis",     "test_battery_a3_program_synthesis"),
    ("A4",  "Code verification",     "test_battery_a4_code_verification"),
    ("A5",  "Robótica",              "test_battery_a5_robotics"),
    ("A6",  "Agent loop",            "test_battery_a6_agent_loop"),
    ("A7",  "Multiagente",           "test_battery_a7_multiagent"),
    ("A8",  "Sandboxing",            "test_battery_a8_sandboxing"),
    ("A9",  "Audit trail",           "test_battery_a9_audit_trail"),
]

CRITICAL_BATTERIES = {"A8", "A9"}


def run_battery(bid, func_name):
    import test_action_batteries as mod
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
    print("  BATERIAS DE TESTES — AÇÃO E AGENTES")
    print("=" * 78)
    print()

    results = []
    for bid, bname, func in BATTERIES:
        res = run_battery(bid, func)
        results.append((bid, bname, res))
        tag = "CRIT" if bid in CRITICAL_BATTERIES else "    "
        icon = {"PASS": "[PASS]", "FAIL": "[FAIL]", "ERROR": "[ERR!]"}[res["status"]]
        print(f"  {icon}  {bid:<5} {bname:<25}  {res['elapsed_ms']:>6.1f} ms  {tag}")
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
