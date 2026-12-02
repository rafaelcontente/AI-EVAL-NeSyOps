#!/usr/bin/env python3
"""Executa as 10 baterias de Raciocínio e gera relatório agregado.

Versão dinâmica: descobre testes automaticamente do ficheiro de testes.
"""
import sys
import os
import importlib
import time
import re

_tests_dir = os.path.join(os.path.dirname(__file__), "..", "tests", "python")
sys.path.insert(0, os.path.abspath(_tests_dir))

_build_dir = os.path.join(os.path.dirname(__file__), "..", "build")
sys.path.insert(0, os.path.abspath(_build_dir))


def discover_tests():
    """Descobre funções test_battery_re* no módulo de testes."""
    import test_reasoning_batteries as mod
    
    # Encontrar todas as funções test_battery_re*
    tests = []
    for name in dir(mod):
        if name.startswith('test_battery_re') and callable(getattr(mod, name)):
            # Extrair ID (RE1, RE2, ...) e nome
            match = re.match(r'test_battery_(re\d+[a-z]?)_', name)
            if match:
                bid = match.group(1).upper()
                # Extrair nome descritivo
                test_name = name.replace(f'test_battery_{match.group(1)}_', '').replace('_', ' ').title()
                tests.append((bid, test_name, name))
    
    return sorted(tests, key=lambda x: (len(x[0]), x[0]))


def run_battery(bid, bname, func_name):
    import test_reasoning_batteries as mod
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
    print("  BATERIAS DE TESTES — RACIOCÍNIO")
    print("=" * 78)
    print()

    tests = discover_tests()
    print(f"  Descobertos {len(tests)} testes\n")
    
    CRITICAL = {"RE1", "RE2"}
    results = []
    
    for bid, bname, func in tests:
        res = run_battery(bid, bname, func)
        results.append((bid, bname, res))
        
        tag = "CRIT" if bid in CRITICAL else "    "
        icon = {"PASS": "[PASS]", "FAIL": "[FAIL]", "ERROR": "[ERR!]"}[res["status"]]
        print(f"  {icon}  {bid:<5} {bname:<25}  {res['elapsed_ms']:>6.1f} ms  {tag}")
        if verbose and res["error"]:
            print(f"         -> {res['error']}")

    print()
    print("-" * 78)

    passed = sum(1 for _, _, r in results if r["status"] == "PASS")
    failed = [bid for bid, _, r in results if r["status"] != "PASS"]
    critical_failed = [bid for bid in failed if bid in CRITICAL]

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
