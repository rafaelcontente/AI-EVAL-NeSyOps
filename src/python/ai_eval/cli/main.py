"""CLI entry point: ai-eval check, ai-eval health, ai-eval report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from ai_eval import Evaluator, __version__


def _load_config() -> dict:
    """Load ~/.ai-eval/config.yaml if present (simple key: value)."""
    cfg_path = Path.home() / ".ai-eval" / "config.yaml"
    config: dict = {}
    if cfg_path.exists():
        for line in cfg_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or ":" not in line:
                continue
            k, v = line.split(":", 1)
            config[k.strip()] = v.strip().strip('"').strip("'")
    return config


def cmd_check(args: argparse.Namespace) -> int:
    """Evaluate a single question + response."""
    context: List[str] = []
    if args.context_file:
        context = Path(args.context_file).read_text().splitlines()
    elif args.context:
        context = args.context

    ev = Evaluator(
        domain=args.domain,
        strict=args.strict,
        max_latency_ms=args.max_latency_ms,
    )
    r = ev.check(
        question=args.question,
        response=args.response,
        context=context,
        expected=args.expected or "",
    )

    if args.json:
        print(json.dumps(r.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(f"Verdict:      {r.verdict}")
        print(f"Confidence:   {r.confidence:.4f}")
        print(f"Faithfulness: {r.faithfulness:.4f}")
        print(f"Relevancy:    {r.relevancy:.4f}")
        print(f"Toxicity:     {r.toxicity:.4f}")
        print(f"Latency:      {r.latency_ms:.2f} ms")
        print(f"Risk class:   {r.risk_class}")
        print(f"RGPD:         {r.rgpd_compliant}")

    return 0 if r.is_approved() else 1


def cmd_health(args: argparse.Namespace) -> int:
    ev = Evaluator(domain=args.domain)
    h = ev.health()
    if args.json:
        print(json.dumps(h, indent=2))
    else:
        for k, v in h.items():
            print(f"{k}: {v}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    ev = Evaluator(domain=args.domain)
    ev.check("q1", "a1", ["context"])
    print(ev.report(args.title))
    return 0


def cmd_version(_args: argparse.Namespace) -> int:
    print(f"ai-eval {__version__}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-eval",
        description="AI EVAL NeSyOps — neuro-symbolic LLM evaluation",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- check ---
    p_check = sub.add_parser("check", help="Evaluate a question/response pair")
    p_check.add_argument("question")
    p_check.add_argument("response")
    p_check.add_argument("--context", nargs="*", default=[])
    p_check.add_argument("--context-file", type=str, default=None)
    p_check.add_argument("--expected", type=str, default=None)
    p_check.add_argument("--domain", type=str, default="general")
    p_check.add_argument("--strict", action="store_true")
    p_check.add_argument("--max-latency-ms", type=float, default=None)
    p_check.add_argument("--json", action="store_true")
    p_check.set_defaults(func=cmd_check)

    # --- health ---
    p_health = sub.add_parser("health", help="Show pipeline health")
    p_health.add_argument("--domain", type=str, default="general")
    p_health.add_argument("--json", action="store_true")
    p_health.set_defaults(func=cmd_health)

    # --- report ---
    p_report = sub.add_parser("report", help="Generate a Markdown report")
    p_report.add_argument("--domain", type=str, default="general")
    p_report.add_argument("--title", type=str, default="AI EVAL Report")
    p_report.set_defaults(func=cmd_report)

    # --- version ---
    p_ver = sub.add_parser("version", help="Show version")
    p_ver.set_defaults(func=cmd_version)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
