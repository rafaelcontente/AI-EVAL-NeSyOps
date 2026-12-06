from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram

_registry: CollectorRegistry | None = None


def get_registry() -> CollectorRegistry:
    global _registry
    if _registry is None:
        _registry = CollectorRegistry()
    return _registry


class MetricsCollector:
    def __init__(self) -> None:
        reg = get_registry()
        self.eval_total = Counter(
            "nesyops_evaluations_total",
            "Total de avaliações",
            ["provider", "model", "decision", "meta_state"],
            registry=reg,
        )
        self.eval_duration = Histogram(
            "nesyops_evaluation_duration_seconds",
            "Tempo de avaliação",
            ["provider", "model"],
            registry=reg,
        )
        self.audit_entries = Gauge(
            "nesyops_audit_chain_entries", "Entradas na audit chain", registry=reg
        )
        self.kill_switch_active = Gauge(
            "nesyops_kill_switch_active", "Kill switch ativo", registry=reg
        )
        self.provider_errors = Counter(
            "nesyops_provider_errors_total",
            "Erros por provider",
            ["provider", "error_type"],
            registry=reg,
        )


_metrics: MetricsCollector | None = None


def get_metrics() -> MetricsCollector:
    global _metrics
    if _metrics is None:
        _metrics = MetricsCollector()
    return _metrics
