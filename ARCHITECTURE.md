# AI EVAL NeSyOps — Architecture Reference

> This document describes the system as it exists today. It is a living reference
> for contributors, reviewers, and auditors. When in doubt, the code is the source
> of truth — this document explains *why* the code is shaped this way.

**Version:** 1.0.0 · **Last updated:** 2026-12-02 · **Status:** Production-ready (M10)

---

## 1. System Overview

AI EVAL NeSyOps is a **neuro-symbolic evaluation framework** that fuses neural
metrics (LLM outputs, embeddings, similarity scores) with symbolic verification
(rules, ontologies, formal constraints) and production supervision (drift,
kill-switches, immutable audit). It is designed to turn opaque AI decisions into
verifiable, explainable, regulator-ready artifacts.

**Design principles:**

- **C++20 on the hot path** — latency-sensitive code (runner, metrics, rules,
  audit chain) lives in C++ and is exposed to Python via pybind11.
- **Python for orchestration** — API, UI, and glue code live in Python.
- **Immutable by default** — every decision is hashed, chained, and exportable.
- **Explainable by construction** — every violation carries a human-readable
  reason; every verdict is backed by traceable evidence.
- **Provider-agnostic** — MCP adapters are swappable; the core does not know
  which LLM is behind a prompt.

---

## 2. Module Map

| Module | Layer | Responsibility | Key types |
|--------|-------|----------------|-----------|
| **M1 — Core** | Foundation | `TestCase`, `EvalResult`, `TestRunner`, `AuditLog` (SHA-256) | `Verdict`, `MetricValue` |
| **M2 — Metrics** | Neural | `FaithfulnessCalculator`, `AnswerRelevancyCalculator`, `ToxicityScorer`, `CostCalculator` | `AggregateMetrics`, `percentile()` |
| **M3 — MCP** | Integration | `MCPClientManager`, `ConnectionPool`, `FallbackHandler`, `ProviderAdapter` interface | `MCPConfig`, `Message`, `ProviderResponse` |
| **M4 — Neuro-Symbolic** | Symbolic | `RuleEngine` (IF-THEN), `Ontology` (class hierarchy + domain/range), `ConfidenceAssessor` | `Violation`, `Decision`, `VerifyResult` |
| **M5 — Supervision** | Production | `DriftDetector`, `KillSwitch`, `AuditChain` (blockchain-style), `ComplianceChecker`, `MetaCognition` | `DriftStatus`, `KillState`, `RiskClass`, `MetaState` |
| **M6 — Data** | Data | `GoldenDataset` (versioned + hashed), `TestCaseGenerator` (seeded), `DataValidator`, `DataLineage` | `GoldenEntry`, `Template`, `LineageNode` |
| **M7 — Reporting** | Output | `TemplateEngine`, `ReportBuilder` (JSON/MD/HTML/TEXT), `AuditExporter`, `ComplianceReportGenerator`, `ModelCard` | `ReportSection`, `AuditExport` |
| **M8 — UI & API** | Surface | FastAPI backend (`/api/*`), `NeSyOrchestrator`, HTML dashboard | `EvalRequest`, `HealthResponse` |
| **M9 — MCP Adapters** | Provider | `ConfigManager` (env-based), `TokenCounter`, `RateLimiter`, `SmartRouter` | `ProviderConfig`, `RoutingDecision` |
| **M10 — Pipeline** | Orchestration | `NeSyPipeline` — end-to-end 4-pathway orchestrator | — |

**Dependency direction:** M1 ← M2 ← M3 ← M4 ← M5 ← M6 ← M7 ← M8 ← M9 ← M10
(lower modules are depended upon by higher ones; no cycles).

---

## 3. Data Flow — End-to-End

The system processes one evaluation request through four sequential pathways.
Each pathway can reject the request independently.

    ┌──────────────────────────────────────────────────────────────────┐
    │  POST /api/evaluate  {question, context, expected_answer, domain}│
    └──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
    ┌──────────────────────────────────────────────────────────────────┐
    │  [1] PERCEPTION  (M1 + M3)                                       │
    │  ─────────────────────────────────────────────────────────────── │
    │  • Build prompt from question + context                          │
    │  • Route through SmartRouter (M9) → pick provider                │
    │  • Acquire connection from ConnectionPool (M3)                   │
    │  • Call provider.complete(messages)                              │
    │  • Release connection back to pool                               │
    │  • Record latency, response, verdict                             │
    │  • If provider fails → FallbackHandler tries next                │
    └──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
    ┌──────────────────────────────────────────────────────────────────┐
    │  [2] KNOWLEDGE  (M4 + M6)                                        │
    │  ─────────────────────────────────────────────────────────────── │
    │  • Validate facts against Ontology (domain/range)                │
    │  • Cross-check response against GoldenDataset (if available)     │
    │  • Produce ontologically_valid: bool                             │
    └──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
    ┌──────────────────────────────────────────────────────────────────┐
    │  [3] REASONING  (M4)                                             │
    │  ─────────────────────────────────────────────────────────────── │
    │  • Compute neural scores: faithfulness, relevancy, toxicity      │
    │  • Evaluate RuleEngine conditions against extracted facts        │
    │  • If conditions match → conclusion MUST hold (else violation)   │
    │  • ConfidenceAssessor aggregates:                                │
    │      confidence = neural_score                                   │
    │                   - hard_violation_penalty × |HARD violations|   │
    │                   - soft_violation_penalty × |SOFT violations|   │
    │                   × 0.5 if !ontologically_valid                  │
    │  • Produce Decision: APPROVE / FLAG / ESCALATE / REJECT          │
    └──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
    ┌──────────────────────────────────────────────────────────────────┐
    │  [4] SUPERVISION  (M5)                                           │
    │  ─────────────────────────────────────────────────────────────── │
    │  • MetaCognition.assess(confidence, ont_valid, |violations|)     │
    │      → CONFIDENT / UNCERTAIN / DONT_KNOW                         │
    │  • DriftDetector.detect(new_embeddings, new_values)              │
    │      → STABLE / WARNING / CRITICAL                               │
    │  • KillSwitch.evaluate(error_rate, violation_rate, p99, n)       │
    │      → ARMED / TRIGGERED / MANUAL_OVERRIDE                       │
    │  • AuditChain.append(payload, decision) — SHA-256 chained        │
    │  • ComplianceChecker.check(use_case, payload)                    │
    │      → risk_class + rgpd_compliant                               │
    │  • DataLineage.add_node(source, transform, parent_id)            │
    └──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
    ┌──────────────────────────────────────────────────────────────────┐
    │  RESPONSE  (M7 + M8)                                             │
    │  ─────────────────────────────────────────────────────────────── │
    │  • JSON payload with verdict, decision, confidence, meta_state   │
    │  • Optional: generate_report() → Markdown / HTML / JSON          │
    │  • Optional: export_audit() → JSON / CSV with integrity hash     │
    └──────────────────────────────────────────────────────────────────┘

---

## 4. Dependencies

### Internal (module → module)

    M10 (Pipeline)
      ├── M1  (Runner, AuditLog)
      ├── M2  (Faithfulness, Relevancy, Toxicity, Cost)
      ├── M3  (MCPClientManager, FallbackHandler)
      ├── M4  (RuleEngine, Ontology, ConfidenceAssessor)
      ├── M5  (DriftDetector, KillSwitch, AuditChain, Compliance, Meta)
      ├── M6  (GoldenDataset, Validator, Lineage)
      └── M7  (ReportBuilder, TemplateEngine)

    M9 (Adapters)
      ├── M3  (ProviderAdapter interface)
      └── (external: libcurl, env vars)

    M8 (API)
      └── M10 (NeSyOrchestrator)

### External

| Dependency | Version | Used by | Purpose |
|------------|---------|---------|---------|
| OpenSSL | ≥1.1 | M1, M5, M7 | SHA-256 hashing |
| GoogleTest | 1.15.2 | tests | C++ unit tests |
| pybind11 | 2.13.6 | bindings | C++ ↔ Python |
| FastAPI | 0.115+ | M8 | HTTP API |
| Uvicorn | — | M8 | ASGI server |
| httpx | — | M8 tests | TestClient |
| libcurl | optional | M9 | HTTP for provider adapters |

---

## 5. Storage & Persistence

| Artifact | Where | Format | Lifetime |
|----------|-------|--------|----------|
| Audit entries | In-memory `AuditChain` | SHA-256 chained | Process lifetime (export to JSON/CSV for persistence) |
| Golden datasets | In-memory `GoldenDataset` | Versioned + content hash | Process lifetime (load from JSON/CSV at startup) |
| Audit log (M1) | In-memory `AuditLog` | SHA-256 per entry | Process lifetime |
| Lineage graph | In-memory `DataLineage` | Node list + parent pointers | Process lifetime |
| API state | In-memory `NeSyOrchestrator` singleton | Python objects | Process lifetime |
| Reports | Generated on demand | JSON / Markdown / HTML | Ephemeral (caller persists) |

**No persistent storage by design.** The framework is stateless between runs;
persistence is the caller's responsibility (export via `AuditExporter`, write
reports to disk, store lineage in a DB).

---

## 6. State Machines

### 6.1 Verdict (M1)

    APPROVED ── response matches expected_answer (exact_match ≥ 0.5)
    FLAGGED  ── response does not match, but not rejected
    REJECTED ── all retries failed

### 6.2 Decision (M4 — ConfidenceAssessor)

    APPROVE  ── confidence ≥ approve_threshold AND no HARD violations AND ontologically_valid
    FLAG     ── escalate_threshold ≤ confidence < approve_threshold
    ESCALATE ── confidence < escalate_threshold
    REJECT   ── HARD violation OR !ontologically_valid

### 6.3 MetaState (M5 — MetaCognition)

    CONFIDENT  ── neural_confidence ≥ dont_know_threshold AND symbolic_consistent AND 0 violations
    UNCERTAIN  ── !symbolic_consistent OR rule_violations > 0
    DONT_KNOW  ── neural_confidence < dont_know_threshold

### 6.4 KillState (M5 — KillSwitch)

    ARMED           ── within thresholds OR insufficient samples
    TRIGGERED       ── error_rate > max OR violation_rate > max OR p99 > max
    MANUAL_OVERRIDE ── operator called trigger_manual()

### 6.5 DriftStatus (M5 — DriftDetector)

    STABLE    ── embedding_drift ≤ threshold AND data_drift ≤ threshold
    WARNING   ── exactly one of the two exceeds its threshold
    CRITICAL  ── both exceed their thresholds

### 6.6 ConnectionStatus (M3)

    IDLE → ACTIVE → IDLE  (normal acquire/release cycle)
    IDLE → CONNECTING → ACTIVE  (future: async connect)
    any → ERROR → DISCONNECTED  (on exception)

### 6.7 RiskClass (M5 — ComplianceChecker, EU AI Act)

    UNACCEPTABLE ── social_scoring, manipulation (Art. 5)
    HIGH         ── credit, employment, medical, law_enforcement, biometric (Annex III)
    LIMITED      ── chatbot, deepfake
    MINIMAL      ── everything else

---

## 7. Guardrails

### 7.1 Compile-time

- `-Wall -Wextra -Wpedantic -Werror` — zero warnings allowed
- C++20 standard enforced
- ASan + `-fno-omit-frame-pointer` in Debug builds
- `[[maybe_unused]]` required for intentionally unused fields/params

### 7.2 Runtime

- **Rate limiting** — `RateLimiter` enforces per-provider RPM (token bucket)
- **Timeouts** — `ProviderConfig.timeout_s` (default 30s); real enforcement
  requires libcurl (M9 adapters) or future `asio` integration
- **Retry budget** — `TestRunner.max_retries` (default 2)
- **Kill switch** — `KillSwitch` halts evaluation when thresholds breached
- **Drift guard** — `DriftDetector` raises WARNING/CRITICAL on distribution shift

### 7.3 Data validation

- `DataValidator` enforces `non_empty`, `is_number`, `positive_number`, `max_length`
- `Ontology.validate_triple()` rejects triples with wrong domain/range
- `AuditChain.verify_integrity()` detects tampering in O(n)

### 7.4 Security

- API keys loaded from environment variables only (`ConfigManager.load_from_env()`)
- No keys hardcoded, no keys logged, no keys in reports
- HTML output is escaped (`escape_html`) to prevent XSS
- JSON output is escaped (`escape_json`) to prevent injection

---

## 8. Failure Modes & Known Limits

### 8.1 Honest limitations

| Area | Current state | Planned fix |
|------|---------------|-------------|
| **Timeout enforcement** | `timeout_s` is stored but not enforced synchronously (M1 runner) | M11: `asio`-based async with real timeouts |
| **Provider adapters** | OpenAI/Anthropic/Google adapters exist but are not compiled (require libcurl) | `brew install curl` + `find_package(CURL REQUIRED)` |
| **Token counting** | Character-based estimate (1 token ≈ 4 chars) | M11: tiktoken (OpenAI), official tokenizers |
| **Faithfulness** | Word-overlap baseline | M11: LLM-judge with chain-of-thought |
| **Answer relevancy** | Jaccard similarity | M11: embedding cosine similarity |
| **Toxicity** | Stub (always returns 0.0) | M11: detoxify model |
| **Conformal prediction** | Stub (linear width) | M11: split conformal with calibration set |
| **Drift detection** | Centroid cosine distance + mean shift | M11: KS test, MMD, embedding drift |
| **PII detection** | Regex for email + 9-digit NIF | M11: NER model (spaCy / transformers) |
| **Persistence** | In-memory only | Caller responsibility; consider SQLite/Postgres export |

### 8.2 Failure scenarios and mitigations

| Scenario | What happens | Mitigation |
|----------|--------------|------------|
| Provider returns 5xx | `HttpClient` throws; `FallbackHandler` tries next provider | Configure ≥2 providers in `SmartRouter` |
| Provider rate-limited (429) | Treated as failure; fallback triggers | `RateLimiter` prevents hitting limit |
| All providers fail | `FallbackHandler` throws `runtime_error` | `KillSwitch` triggers; operator alerted |
| Audit chain tampered | `verify_integrity()` returns false | Export chain externally; compare hashes |
| Drift CRITICAL | `DriftDetector` reports CRITICAL | Operator reviews; consider retraining |
| Kill switch triggered | Further evaluations blocked | `KillSwitch.reset()` after investigation |
| Ontology mismatch | `validate_triple()` fails; `Decision = REJECT` | Review ontology; add missing classes |
| Rule violation (HARD) | `Decision = REJECT` | Fix rule or fix model output |
| Rule violation (SOFT) | Confidence penalized; may FLAG | Review rule severity |
| MetaState = DONT_KNOW | `should_escalate = true` | Route to human reviewer |

### 8.3 Performance characteristics

- **Time complexity** — `AuditChain.verify_integrity()` is O(n); `RuleEngine.check()` is O(R × C) where R = rules, C = conditions per rule
- **Space complexity** — `AuditChain` stores full payload per entry; consider pruning for long-running processes
- **Thread safety** — `MCPClientManager`, `ConnectionPool`, `RateLimiter`, `AuditChain` are mutex-protected; `TestRunner` is NOT thread-safe (one runner per thread)
- **Memory** — ~47 MB baseline; grows linearly with audit chain size

---

## 9. Extension Points

The system is designed to be extended without modifying core code:

| Extension point | How | Example |
|-----------------|-----|---------|
| New provider | Implement `ProviderAdapter` interface | `OpenAIAdapter`, `AnthropicAdapter` |
| New metric | Add class with `compute()` method | `BleuScore`, `RougeL` |
| New rule | Add `Rule` to `RuleEngine` at runtime | Domain-specific constraints |
| New ontology class | Call `Ontology.add_class()` | Domain taxonomy |
| New report format | Add `Format` enum value + `build_*()` method | PDF, LaTeX |
| New drift detector | Implement alternative distance metric | MMD, KS test |
| New compliance framework | Extend `ComplianceChecker` | HIPAA, SOC 2 |

---

## 10. Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-12-02 | M10 complete — 10 modules, 208 tests, production-ready |
| 0.9.0 | 2026-11-28 | M9 — MCP adapters, token counter, rate limiter, smart router |
| 0.8.0 | 2026-11-25 | M8 — FastAPI + NeSyOrchestrator + HTML dashboard |
| 0.7.0 | 2026-11-22 | M7 — Reporting (template, report builder, audit exporter, model card) |
| 0.6.0 | 2026-11-19 | M6 — Data (golden dataset, generator, validator, lineage) |
| 0.5.0 | 2026-11-16 | M5 — Supervision (drift, kill switch, audit chain, compliance, meta-cognition) |
| 0.4.0 | 2026-11-13 | M4 — Neuro-symbolic (rule engine, ontology, verifier, confidence) |
| 0.3.0 | 2026-11-10 | M3 — MCP integration (client manager, pool, fallback) |
| 0.2.0 | 2026-11-07 | M2 — Metrics (faithfulness, relevancy, toxicity, cost) |
| 0.1.0 | 2026-11-04 | M1 — Core engine (runner, audit log, aggregate metrics) |

---

<p align="center">
  <em>This document is a living reference. When it disagrees with the code, the code wins — but please file an issue so we can fix the document.</em>
</p>
