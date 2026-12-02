"""Command-line interface for AI EVAL NeSyOps."""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .evaluator import Evaluator, EvaluationSession


def cmd_check(args: argparse.Namespace) -> int:
    """Evaluate a single question/response pair."""
    ev = Evaluator(
        domain=args.domain,
        strict=args.strict,
        max_latency_ms=args.max_latency_ms,
    )
    
    result = ev.check(
        question=args.question,
        response=args.response,
        context=args.context or [],
        expected=args.expected or "",
    )
    
    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(f"Verdict:       {result.verdict}")
        print(f"Confidence:    {result.confidence:.4f}")
        print(f"Faithfulness:  {result.faithfulness:.4f}")
        print(f"Relevancy:     {result.relevancy:.4f}")
        print(f"Toxicity:      {result.toxicity:.4f}")
        print(f"Latency:       {result.latency_ms:.2f} ms")
        print(f"Risk class:    {result.risk_class}")
        print(f"RGPD compliant:{result.rgpd_compliant}")
    
    return 0 if result.is_approved() else 1


def cmd_batch(args: argparse.Namespace) -> int:
    """Evaluate a batch of items from JSONL file."""
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: {input_path} not found", file=sys.stderr)
        return 1
    
    # Read JSONL
    items = []
    with input_path.open() as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    
    ev = Evaluator(domain=args.domain, strict=args.strict)
    results = ev.batch(items)
    
    # Output
    output_path = Path(args.output) if args.output else None
    
    if output_path:
        with output_path.open("w") as f:
            for r in results:
                f.write(json.dumps(r.to_dict()) + "\n")
        print(f"Wrote {len(results)} results to {output_path}")
    else:
        for r in results:
            print(json.dumps(r.to_dict()))
    
    # Summary
    approved = sum(1 for r in results if r.is_approved())
    print(f"\nSummary: {approved}/{len(results)} approved", file=sys.stderr)
    
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    """Generate a Markdown report."""
    ev = Evaluator(domain=args.domain)
    
    # Load items if provided
    if args.input:
        input_path = Path(args.input)
        with input_path.open() as f:
            items = [json.loads(line.strip()) for line in f if line.strip()]
        ev.batch(items)
    
    report = ev.report(args.title)
    
    if args.output:
        Path(args.output).write_text(report)
        print(f"Wrote report to {args.output}")
    else:
        print(report)
    
    return 0


def cmd_health(args: argparse.Namespace) -> int:
    """Show pipeline health."""
    ev = Evaluator(domain=args.domain)
    health = ev.health()
    
    if args.json:
        print(json.dumps(health, indent=2))
    else:
        for key, value in health.items():
            print(f"{key}: {value}")
    
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ai-eval",
        description="AI EVAL NeSyOps — Neuro-symbolic LLM evaluation",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # check
    p_check = subparsers.add_parser("check", help="Evaluate a single Q/A pair")
    p_check.add_argument("question", help="Question text")
    p_check.add_argument("response", help="Response text")
    p_check.add_argument("--context", nargs="*", help="Context passages")
    p_check.add_argument("--expected", help="Expected answer")
    p_check.add_argument("--domain", default="general", help="Domain")
    p_check.add_argument("--strict", action="store_true", help="Fail on FLAGGED/REJECTED")
    p_check.add_argument("--max-latency-ms", type=float, help="Max latency budget")
    p_check.add_argument("--json", action="store_true", help="JSON output")
    p_check.set_defaults(func=cmd_check)
    
    # batch
    p_batch = subparsers.add_parser("batch", help="Evaluate JSONL file")
    p_batch.add_argument("input", help="Input JSONL file")
    p_batch.add_argument("--output", "-o", help="Output JSONL file")
    p_batch.add_argument("--domain", default="general", help="Domain")
    p_batch.add_argument("--strict", action="store_true", help="Fail on FLAGGED/REJECTED")
    p_batch.set_defaults(func=cmd_batch)
    
    # report
    p_report = subparsers.add_parser("report", help="Generate Markdown report")
    p_report.add_argument("--title", default="AI EVAL Report", help="Report title")
    p_report.add_argument("--input", help="Optional JSONL input")
    p_report.add_argument("--output", "-o", help="Output Markdown file")
    p_report.add_argument("--domain", default="general", help="Domain")
    p_report.set_defaults(func=cmd_report)
    
    # health
    p_health = subparsers.add_parser("health", help="Show pipeline health")
    p_health.add_argument("--domain", default="general", help="Domain")
    p_health.add_argument("--json", action="store_true", help="JSON output")
    p_health.set_defaults(func=cmd_health)
    
    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
