"""High-level SDK for AI EVAL NeSyOps.

This is the public API for developers integrating AI EVAL into their code.
The NeSyPipeline remains the internal engine; Evaluator is the clean facade.

Example (basic):
    >>> from ai_eval import Evaluator
    >>> ev = Evaluator(domain="finance")
    >>> result = ev.check("What is inflation?", response="...", context=[...])
    >>> print(result.verdict)  # APPROVED / FLAGGED / REJECTED

Example (decorator):
    >>> from ai_eval import evaluate
    >>> @evaluate(domain="legal")
    ... def answer_legal_question(question, context):
    ...     return llm.generate(question, context)

Example (context manager):
    >>> from ai_eval import evaluation_session
    >>> with evaluation_session(domain="health") as session:
    ...     for q in questions:
    ...         session.check(q, llm.generate(q))
    ...     print(session.summary())
"""

from __future__ import annotations

import functools
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

import structlog

from .pipeline import NeSyPipeline

logger = structlog.get_logger(__name__)


@dataclass
class EvaluationResult:
    """Result of a single evaluation."""

    question: str
    response: str
    context: list[str]
    verdict: str
    confidence: float
    faithfulness: float
    relevancy: float
    toxicity: float
    meta_state: str
    should_escalate: bool
    latency_ms: float
    audit_size: int
    risk_class: int = 0
    rgpd_compliant: bool = True
    metadata: dict = field(default_factory=dict)

    def is_approved(self) -> bool:
        return self.verdict == "Verdict.APPROVED"

    def is_flagged(self) -> bool:
        return self.verdict == "Verdict.FLAGGED"

    def is_rejected(self) -> bool:
        return self.verdict == "Verdict.REJECTED"

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "response": self.response,
            "context": self.context,
            "verdict": self.verdict,
            "confidence": self.confidence,
            "faithfulness": self.faithfulness,
            "relevancy": self.relevancy,
            "toxicity": self.toxicity,
            "meta_state": self.meta_state,
            "should_escalate": self.should_escalate,
            "latency_ms": self.latency_ms,
            "audit_size": self.audit_size,
            "risk_class": self.risk_class,
            "rgpd_compliant": self.rgpd_compliant,
            "metadata": self.metadata,
        }


class Evaluator:
    """Clean facade over NeSyPipeline.

    Args:
        domain: Application domain (general, finance, legal, health, ...)
        strict: If True, any FLAGGED result raises an exception
        max_latency_ms: If set, results slower than this are FLAGGED

    Example:
        >>> ev = Evaluator(domain="finance", strict=False)
        >>> r = ev.check("What is P/E ratio?", "Price over earnings", ["P/E = Price/EPS"])
        >>> print(r.verdict, r.confidence)
    """

    def __init__(
        self,
        domain: str = "general",
        strict: bool = False,
        max_latency_ms: float | None = None,
    ):
        self.domain = domain
        self.strict = strict
        self.max_latency_ms = max_latency_ms
        self._pipeline = NeSyPipeline(domain=domain)

    def check(
        self,
        question: str,
        response: str,
        context: list[str] | None = None,
        expected: str = "",
        metadata: dict | None = None,
    ) -> EvaluationResult:
        """Evaluate a single (question, response) pair.

        Args:
            question: The user question
            response: The LLM-generated response to evaluate
            context: Optional list of grounding context passages
            expected: Optional expected answer (for accuracy checks)
            metadata: Optional metadata to attach to the result

        Returns:
            EvaluationResult with verdict, metrics, and audit trail

        Raises:
            EvaluationFlagged: If strict=True and result is FLAGGED/REJECTED
        """
        context = context or []
        t0 = time.perf_counter()

        raw = self._pipeline.evaluate(question, context, expected)
        latency_ms = (time.perf_counter() - t0) * 1000

        # Compliance check
        try:
            comp = self._pipeline.compliance.check(self.domain, response)
            risk_class = int(comp.risk_class)
            rgpd_compliant = bool(comp.rgpd_compliant)
        except (ValueError, KeyError, AttributeError) as e:
            logger.warning(
                "compliance_check_failed",
                question=question[:50],
                error=str(e),
                fallback="risk_class=0, rgpd_compliant=True",
            )
            risk_class = 0
            rgpd_compliant = True

        # Latency enforcement
        verdict = raw.get("verdict", "Verdict.FLAGGED")
        if self.max_latency_ms and latency_ms > self.max_latency_ms:
            verdict = "Verdict.FLAGGED"

        result = EvaluationResult(
            question=question,
            response=response,
            context=context,
            verdict=verdict,
            confidence=float(raw.get("confidence", 0.0)),
            faithfulness=float(raw.get("faithfulness", 0.0)),
            relevancy=float(raw.get("relevancy", 0.0)),
            toxicity=float(raw.get("toxicity", 0.0)),
            meta_state=str(raw.get("meta_state", "UNKNOWN")),
            should_escalate=bool(raw.get("should_escalate", False)),
            latency_ms=latency_ms,
            audit_size=int(raw.get("audit_size", 0)),
            risk_class=risk_class,
            rgpd_compliant=rgpd_compliant,
            metadata=metadata or {},
        )

        if self.strict and not result.is_approved():
            raise EvaluationFlagged(result)

        return result

    def batch(
        self,
        items: list[dict],
    ) -> list[EvaluationResult]:
        """Evaluate a batch of items.

        Each item must have 'question' and 'response' keys.
        Optional: 'context', 'expected', 'metadata'.

        Returns list of EvaluationResult in the same order.
        """
        return [
            self.check(
                question=item["question"],
                response=item["response"],
                context=item.get("context"),
                expected=item.get("expected", ""),
                metadata=item.get("metadata"),
            )
            for item in items
        ]

    def health(self) -> dict:
        """Return pipeline health status."""
        return self._pipeline.health()

    def report(self, title: str = "AI EVAL Report") -> str:
        """Generate a Markdown report of all evaluations performed."""
        return self._pipeline.generate_report(title)


class EvaluationFlagged(Exception):
    """Raised when strict=True and an evaluation is FLAGGED/REJECTED."""

    def __init__(self, result: EvaluationResult):
        self.result = result
        super().__init__(
            f"Evaluation {result.verdict} for question: {result.question!r} "
            f"(confidence={result.confidence:.2f}, faithfulness={result.faithfulness:.2f})"
        )


# ---------------------------------------------------------------------------
# Decorator API
# ---------------------------------------------------------------------------


def evaluate(
    domain: str = "general",
    strict: bool = False,
    max_latency_ms: float | None = None,
    context_arg: str | None = None,
):
    """Decorator that auto-evaluates the return value of a function.

    The decorated function's first positional argument is treated as the question,
    and its return value as the response. The function gains a `.last_evaluation`
    attribute after each call.

    Args:
        domain: Application domain
        strict: Raise EvaluationFlagged if not APPROVED
        max_latency_ms: Flag slow responses
        context_arg: Name of kwarg to use as context (default: "context" if present)

    Example:
        >>> @evaluate(domain="finance")
        ... def answer(question, context=None):
        ...     return llm.generate(question, context or [])
        ...
        >>> result = answer("What is inflation?", context=["..."])
        >>> answer.last_evaluation.verdict
        'Verdict.APPROVED'
    """

    def decorator(fn: Callable) -> Callable:
        evaluator = Evaluator(domain=domain, strict=strict, max_latency_ms=max_latency_ms)
        fn.last_evaluation: EvaluationResult | None = None
        fn.evaluator = evaluator

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            # First positional arg = question
            if not args:
                raise TypeError(
                    f"{fn.__name__}() must receive the question as first positional arg"
                )
            question = str(args[0])

            # Extract context
            context = None
            if context_arg and context_arg in kwargs:
                context = kwargs[context_arg]
            elif "context" in kwargs:
                context = kwargs["context"]

            # Call the wrapped function to get the response
            response = fn(*args, **kwargs)
            response_str = str(response) if not isinstance(response, str) else response

            # Evaluate
            result = evaluator.check(
                question=question,
                response=response_str,
                context=context or [],
            )
            wrapper.last_evaluation = result  # type: ignore[attr-defined]
            return response

        wrapper.last_evaluation = None  # type: ignore[attr-defined]
        wrapper.evaluator = evaluator  # type: ignore[attr-defined]
        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# Context manager API
# ---------------------------------------------------------------------------


@dataclass
class _SessionSummary:
    """Summary of an evaluation session."""

    domain: str
    total: int
    approved: int
    flagged: int
    rejected: int
    avg_confidence: float
    avg_latency_ms: float
    results: list[EvaluationResult] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "domain": self.domain,
            "total": self.total,
            "approved": self.approved,
            "flagged": self.flagged,
            "rejected": self.rejected,
            "avg_confidence": round(self.avg_confidence, 4),
            "avg_latency_ms": round(self.avg_latency_ms, 2),
        }


class EvaluationSession:
    """Accumulates evaluations over a session and produces a summary."""

    def __init__(self, domain: str = "general", **kwargs: Any):
        self._evaluator = Evaluator(domain=domain, **kwargs)
        self._results: list[EvaluationResult] = []

    def check(self, *args: Any, **kwargs: Any) -> EvaluationResult:
        r = self._evaluator.check(*args, **kwargs)
        self._results.append(r)
        return r

    @property
    def results(self) -> list[EvaluationResult]:
        return list(self._results)

    def summary(self) -> _SessionSummary:
        n = len(self._results)
        if n == 0:
            return _SessionSummary(
                domain=self._evaluator.domain,
                total=0,
                approved=0,
                flagged=0,
                rejected=0,
                avg_confidence=0.0,
                avg_latency_ms=0.0,
            )
        return _SessionSummary(
            domain=self._evaluator.domain,
            total=n,
            approved=sum(1 for r in self._results if r.is_approved()),
            flagged=sum(1 for r in self._results if r.is_flagged()),
            rejected=sum(1 for r in self._results if r.is_rejected()),
            avg_confidence=sum(r.confidence for r in self._results) / n,
            avg_latency_ms=sum(r.latency_ms for r in self._results) / n,
            results=self._results,
        )

    def report(self, title: str = "Session Report") -> str:
        return self._evaluator.report(title)


@contextmanager
def evaluation_session(domain: str = "general", **kwargs: Any) -> Iterator[EvaluationSession]:
    """Context manager for batched evaluations.

    Example:
        >>> with evaluation_session(domain="health") as session:
        ...     for q in questions:
        ...         session.check(q, llm.generate(q))
        ...     print(session.summary().to_dict())
    """
    yield EvaluationSession(domain=domain, **kwargs)
