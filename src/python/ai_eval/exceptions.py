from __future__ import annotations

from typing import Any


class NeSyOpsError(Exception):
    message: str = "AI-EVAL-NeSyOps error"

    def __init__(self, detail: str = "", **kwargs: Any) -> None:
        self.detail = detail
        self.context = kwargs
        super().__init__(f"{self.message}: {detail}" if detail else self.message)


class EvaluationError(NeSyOpsError):
    message = "Evaluation failed"


class ComplianceCheckError(NeSyOpsError):
    message = "Compliance check failed"


class AuditChainIntegrityError(NeSyOpsError):
    message = "Audit chain integrity violation"


class ProviderUnavailableError(NeSyOpsError):
    message = "LLM provider unavailable"


class ProviderRateLimitError(NeSyOpsError):
    message = "LLM provider rate limit exceeded"


class ProviderTimeoutError(NeSyOpsError):
    message = "LLM provider timeout"


class KillSwitchTriggered(NeSyOpsError):
    message = "Kill switch triggered — sistema em modo seguro"


class DriftDetected(NeSyOpsError):
    message = "Data/model drift detected"


class InputValidationError(NeSyOpsError):
    message = "Input validation failed"
