# 🧠 AI EVAL NeSyOps — Architecture Decisions

<p align="center">
  <img src="https://img.shields.io/badge/ADRs-22%20decisions-6366f1?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Status-Active-22c55e?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Last%20Updated-2026--12--02-3b82f6?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Scope-M1%E2%80%93M10-f59e0b?style=for-the-badge"/>
</p>

> This document records the **why** behind the **what**. It is a collection of
> Architecture Decision Records (ADRs) that explain the reasoning behind every
> non-obvious choice in the system. When the code seems arbitrary, the answer
> is probably here.

---

## 📖 How to read this document

Each decision follows this structure:

- 🎯 **Context** — what problem we were trying to solve
- ⚡ **Decision** — what we chose
- 💡 **Justification** — why we chose it
- ❌ **Alternatives rejected** — what else we considered and why we didn't pick it
- 📊 **Consequences** — what this choice gives us and what it costs us

Decisions are numbered chronologically. Later decisions may reference earlier ones.

---

## 🎯 ADR-001 — C++ on the hot path, Python for orchestration

**Context:** The system must evaluate AI outputs with sub-millisecond latency
while remaining easy to extend, test, and integrate with Python ML tooling.

**Decision:** Core evaluation logic (runner, metrics, rules, audit chain,
verifier) is written in **C++20** and exposed to Python via **pybind11**.
Orchestration, API, UI, and glue code are in **Python**.

**Justification:**
- ⚡ Latency-sensitive code (hashing, rule evaluation, metric computation) benefits
  from C++ compilation and `-O2` optimization.
- 🐍 Python gives us FastAPI, pytest, pydantic, and the entire ML ecosystem for
  free.
- 🔗 pybind11 provides zero-overhead bindings with full STL interop.

**Alternatives rejected:**
- ❌ **Pure Python:** rejected — 47x slower on hot path (see benchmarks in README).
- ❌ **Pure C++ with embedded HTTP:** rejected — FastAPI + pydantic + Swagger is
  hard to beat for API ergonomics.
- ⚠️ **Rust:** considered, but pybind11 + C++20 was faster to ship and we already
  had OpenSSL integration working.

**Consequences:**
- ✅ 47x latency improvement over pure Python.
- ✅ Zero-copy bindings for STL types.
- ⚠️ Two-language build system (CMake + Makefile).
- ⚠️ Contributors need C++20 knowledge for core changes.

---

## 🔗 ADR-002 — pybind11 over ctypes / cffi / nanobind

**Context:** We needed to expose C++ classes (with STL containers, enums, and
inheritance) to Python.

**Decision:** **pybind11 v2.13.6**.

**Justification:**
- 🎯 Native support for `std::function`, `std::vector`, `std::unordered_map`,
  `std::shared_ptr`, and enum classes.
- 📦 Header-only, no runtime dependency.
- 🏆 Mature (10+ years), well-documented, used by PyTorch, scikit-learn, etc.
- 🧬 `py::class_<Derived, Base>` handles inheritance correctly (critical for
  `ProviderAdapter` → `MockProvider`).

**Alternatives rejected:**
- ❌ **ctypes:** rejected — no C++ name mangling support, no STL interop.
- ❌ **cffi:** rejected — C-only, no C++ support.
- ⚠️ **nanobind:** considered — faster compile times, but pybind11 was already
  integrated and the performance difference is negligible for our use case.
- ❌ **SWIG:** rejected — generated code is unreadable, hard to debug.

**Consequences:**
- ✅ Clean Python API that mirrors C++ classes.
- ✅ Full type safety across the boundary.
- ⚠️ Compile times increase (~15s for bindings).
- ⚠️ Must register base classes before derived classes (see ADR-019).

---

## 🧩 ADR-003 — Deterministic rules over LLM judge for verification

**Context:** We needed to verify that AI outputs satisfy domain constraints
(e.g., "a T4 apartment must have ≥3 rooms").

**Decision:** Use a **deterministic `RuleEngine`** with explicit IF-THEN rules and
**HARD/SOFT severity**, not an LLM judge.

**Justification:**
- 🔍 Deterministic rules are **auditable**: a regulator can read the rule and
  verify the verdict.
- 🎲 LLM judges are **non-deterministic**: the same input can produce different
  verdicts across runs or model versions.
- ⚡ Rules are **fast**: O(R × C) where R = rules, C = conditions. LLM judges add
  500ms–2s latency per evaluation.
- 💰 Rules are **cheap**: $0.00 vs $0.01–$0.05 per evaluation for LLM judges.

**Alternatives rejected:**
- ❌ **LLM judge (GPT-4 as verifier):** rejected — non-deterministic, expensive,
  slow, and the judge itself needs verification (infinite regress).
- ⚠️ **Hybrid (rules + LLM fallback):** planned for M11 — rules first, LLM only
  when rules are silent.

**Consequences:**
- ✅ Verdicts are reproducible and explainable.
- ✅ Zero latency overhead.
- ✅ Zero cost overhead.
- ⚠️ Rules must be authored manually (domain expert effort).
- ⚠️ Rules cannot capture nuanced semantic constraints (e.g., "the tone is
  appropriate for a medical context").

---

## 📊 ADR-004 — Word-overlap baseline for faithfulness (not embeddings)

**Context:** We needed to measure whether a response is supported by the
provided context (RAG faithfulness).

**Decision:** Start with **word-overlap** (fraction of response words present in
context). Plan embeddings-based faithfulness for M11.

**Justification:**
- 🎯 Word-overlap is **deterministic**, **fast**, and **interpretable**.
- 🎣 It catches the most common failure mode: hallucination of facts not in
  context.
- 💸 Embeddings require a model (OpenAI, SentenceTransformers) which adds cost,
  latency, and a new dependency.

**Alternatives rejected:**
- ⚠️ **Cosine similarity on embeddings:** deferred to M11 — requires model selection,
  API keys, and adds 50–200ms latency.
- ⚠️ **NLI model (entailment):** deferred to M11 — same reasons, plus model hosting.

**Consequences:**
- ✅ Zero dependencies, zero cost, <0.01ms latency.
- ✅ Interpretable: "3 out of 5 words are in context".
- ⚠️ Cannot capture semantic equivalence ("Lisbon" vs "capital of Portugal").
- ⚠️ Sensitive to synonyms and paraphrasing.

---

## 📐 ADR-005 — Jaccard similarity for answer relevancy (not embeddings)

**Context:** We needed to measure whether a response addresses the question.

**Decision:** **Jaccard similarity** (intersection over union of word sets).

**Justification:**
- 🎯 Same reasoning as ADR-004: deterministic, fast, interpretable.
- 📉 Jaccard penalizes responses that introduce irrelevant vocabulary.

**Alternatives rejected:**
- ⚠️ **Embedding cosine similarity:** deferred to M11.
- ❌ **LLM-as-judge:** rejected (see ADR-003).

**Consequences:**
- ✅ Fast, cheap, deterministic.
- ⚠️ Cannot capture semantic relevance ("capital of Portugal" vs "Lisbon").

---

## 🔗 ADR-006 — SHA-256 chained audit trail (blockchain-style)

**Context:** We needed an immutable record of every evaluation decision that
could withstand tampering and be presented to an auditor.

**Decision:** Each audit entry stores `SHA-256(previous_hash + payload + decision + entry_id)`.
Verification walks the chain in O(n).

**Justification:**
- 🛡️ Chained hashing makes tampering detectable: changing one entry invalidates
  all subsequent hashes.
- 🔐 SHA-256 is NIST-standard, widely audited, and available via OpenSSL.
- 💾 In-memory chain is fast; export to JSON/CSV for persistence.

**Alternatives rejected:**
- ❌ **Simple log (no chaining):** rejected — tamperable without detection.
- ❌ **Merkle tree:** overkill for linear audit trails; adds complexity without
  benefit for our use case.
- ❌ **External blockchain (Ethereum, etc.):** rejected — adds cost, latency, and
  dependency; our threat model is internal tampering, not Byzantine faults.

**Consequences:**
- ✅ Tamper-evident: any modification is detectable.
- ✅ O(n) verification, O(1) append.
- ✅ Exportable to JSON/CSV with integrity hash.
- ⚠️ In-memory only; persistence is caller's responsibility.
- ⚠️ Cannot prove *when* an entry was created (no trusted timestamp).

---

## 💾 ADR-007 — In-memory storage, no persistent DB

**Context:** We needed to decide where to store audit entries, golden datasets,
lineage graphs, and evaluation results.

**Decision:** Everything is **in-memory**. Persistence is the caller's
responsibility (export via `AuditExporter`, write reports to disk, store lineage
in a DB).

**Justification:**
- 📚 The framework is a **library**, not a service. It should not impose a
  database choice.
- ⚡ In-memory storage is fast (~47 MB baseline) and simple.
- 🎯 Callers have diverse persistence needs (SQLite, Postgres, S3, etc.).

**Alternatives rejected:**
- ❌ **SQLite embedded:** rejected — adds dependency, forces a schema, limits
  deployment options.
- ❌ **Postgres required:** rejected — overkill for a library.

**Consequences:**
- ✅ Zero persistence dependencies.
- ✅ Fast, simple, portable.
- ⚠️ Data is lost on process exit unless exported.
- ⚠️ Caller must implement persistence layer.

---

## 🎭 ADR-008 — Mock provider first, real adapters later

**Context:** We needed to test the MCP integration layer without depending on
external APIs.

**Decision:** Build **`MockProvider`** first, integrate it into all tests, then add
real adapters (OpenAI, Anthropic, Google) as optional components.

**Justification:**
- 🎯 Tests must be **deterministic** and **offline**. Real API calls introduce
  flakiness, cost, and rate limits.
- 🧩 `MockProvider` implements the `ProviderAdapter` interface, so real adapters
  are drop-in replacements.
- 🔑 Real adapters require API keys and libcurl, which not all developers have.

**Alternatives rejected:**
- ❌ **Real APIs in tests:** rejected — flaky, costly, requires credentials.
- ⚠️ **Recorded HTTP responses (VCR):** considered, but MockProvider is simpler and
  more deterministic.

**Consequences:**
- ✅ Tests are fast, deterministic, offline.
- ✅ Real adapters are optional (libcurl not required for build).
- ⚠️ Mock responses do not exercise real API error handling.
- ⚠️ Real adapters are not compiled by default (see README).

---

## ⏱️ ADR-009 — Remove std::async from TestRunner (macOS libc++ bug)

**Context:** The initial `TestRunner` used `std::async` with `std::launch::async`
to enforce timeouts. On macOS (AppleClang, libc++), the destructor of
`std::future` obtained via `std::async` **blocks until the thread completes**,
making timeouts ineffective.

**Decision:** Remove `std::async`. Use synchronous calls with retry logic.
Timeout enforcement deferred to M11 (asio-based async).

**Justification:**
- 🐛 The libc++ behavior is a known bug (LWG 2406) and is unlikely to be fixed
  soon.
- 🎯 Synchronous calls are simpler and work correctly on all platforms.
- 💾 Timeout is still stored in `ProviderConfig.timeout_s` for future use.

**Alternatives rejected:**
- ❌ **std::thread + manual join with timeout:** rejected — complex, error-prone.
- ⚠️ **Boost.Asio:** deferred to M11 — adds dependency.
- ❌ **Platform-specific workarounds:** rejected — not portable.

**Consequences:**
- ✅ Tests pass on macOS, Linux, Windows.
- ✅ Simpler code.
- ⚠️ No real timeout enforcement until M11.
- ⚠️ `timeout_s_` is marked `[[maybe_unused]]` (ugly but necessary).

---

## 🏛️ ADR-010 — Minimal ontology (transitive subclass) vs full OWL

**Context:** We needed to validate that facts conform to a domain model (e.g.,
"a Moradia is an Imovel, and temQuartos has domain Imovel and range Numero").

**Decision:** Implement a **minimal ontology** with transitive subclass checking
and domain/range constraints. Do not implement full OWL/RDF.

**Justification:**
- 🎯 Our use case is **validation**, not **reasoning**. We only need to check
  "is X a subclass of Y?" and "does property P apply to (X, Y)?".
- ⚡ Full OWL requires a reasoner (Pellet, HermiT) which is heavy and complex.
- 🎯 Minimal ontology is fast, simple, and sufficient for our rules.

**Alternatives rejected:**
- ❌ **OWL/RDF with reasoner:** rejected — overkill, adds dependency, slow.
- ⚠️ **Schema.org:** considered for vocabulary, but we need custom classes.
- ❌ **No ontology:** rejected — we need symbolic validation.

**Consequences:**
- ✅ Fast, simple, no external dependencies.
- ✅ Sufficient for our rule engine.
- ⚠️ Cannot express complex constraints (cardinality, disjointness, etc.).
- ⚠️ Not interoperable with external ontologies.

---

## 🪣 ADR-011 — Token bucket rate limiter (not leaky bucket)

**Context:** We needed to enforce per-provider rate limits (requests per minute).

**Decision:** **Token bucket** algorithm. Each provider has a bucket with capacity
= RPM; each request consumes one token; tokens refill at RPM/60 per second.

**Justification:**
- 🌊 Token bucket allows **burst** traffic (up to bucket capacity) while enforcing
  average rate. This matches how most APIs work (they allow short bursts).
- ⚡ Simple to implement, O(1) per request.

**Alternatives rejected:**
- ❌ **Leaky bucket:** rejected — does not allow bursts; enforces strict constant
  rate.
- ⚠️ **Sliding window:** considered, but token bucket is simpler and sufficient.

**Consequences:**
- ✅ Allows bursts, enforces average rate.
- ✅ Simple, fast, O(1).
- ⚠️ Does not track exact request timestamps (only token count).

---

## 🧭 ADR-012 — Smart router with 4 strategies (cost/quality/latency/balanced)

**Context:** We needed to choose which provider to use for a given request.

**Decision:** `SmartRouter` supports **4 strategies**: COST (cheapest), QUALITY
(highest quality score), LATENCY (fastest), BALANCED (weighted combination).

**Justification:**
- 🎯 Different use cases have different priorities (batch processing → COST,
  real-time → LATENCY, critical decisions → QUALITY).
- ⚖️ BALANCED strategy uses weights (0.5 quality, 0.3 cost, 0.2 latency) that can
  be tuned.

**Alternatives rejected:**
- ❌ **Single strategy (e.g., always cheapest):** rejected — too rigid.
- ⚠️ **ML-based routing:** deferred to M11 — requires training data.

**Consequences:**
- ✅ Flexible, tunable.
- ✅ Simple to understand and test.
- ⚠️ Quality/latency estimates are hardcoded (not learned).

---

## 🛑 ADR-013 — Kill switch thresholds (configurable, not hardcoded)

**Context:** We needed to automatically halt evaluation when the system is
unhealthy.

**Decision:** `KillSwitch` has **configurable thresholds**: `max_error_rate` (10%),
`max_violation_rate` (5%), `max_latency_p99_ms` (5000ms), `min_samples` (10).

**Justification:**
- 🎯 Thresholds depend on the use case (medical → stricter, chatbot → looser).
- 🧊 `min_samples` prevents false positives during cold start.

**Alternatives rejected:**
- ❌ **Hardcoded thresholds:** rejected — not portable across use cases.
- ⚠️ **ML-based anomaly detection:** deferred to M11.

**Consequences:**
- ✅ Configurable, use-case-specific.
- ✅ Prevents false positives during cold start.
- ⚠️ Thresholds must be tuned manually.

---

## 📏 ADR-014 — Conformal prediction stub (linear width)

**Context:** We needed to provide uncertainty estimates with statistical
guarantees.

**Decision:** Implement a **stub conformal interval**: `[point - width, point + width]`
where `width = uncertainty × (1 - alpha) × 2`. Plan split conformal with
calibration set for M11.

**Justification:**
- 🎯 Conformal prediction provides **frequentist coverage guarantees** (e.g.,
  "the true value is in the interval 95% of the time").
- 🧩 Stub allows us to expose the interface now and improve the algorithm later
  without breaking changes.

**Alternatives rejected:**
- ❌ **Bayesian uncertainty:** rejected — requires model-specific implementation.
- ❌ **No uncertainty:** rejected — we need to know when we don't know.

**Consequences:**
- ✅ Interface is stable; algorithm can improve.
- ✅ Exposes uncertainty to callers.
- ⚠️ Stub does not provide real coverage guarantees.

---

## 🖥️ ADR-015 — Minimal HTML dashboard (not React)

**Context:** We needed a UI to visualize evaluation results.

**Decision:** **Single-file HTML dashboard** with inline CSS and JS, served
statically by FastAPI.

**Justification:**
- 🎯 The dashboard is a **demo**, not a product. It should be simple to run and
  modify.
- ⚛️ React adds build complexity (webpack, npm, etc.) for minimal benefit.
- 📦 Single-file HTML is portable (no build step, no dependencies).

**Alternatives rejected:**
- ❌ **React + Vite:** rejected — overkill for a demo, adds build complexity.
- ⚠️ **Streamlit:** considered, but FastAPI + static HTML is more flexible.
- ⚠️ **Gradio:** considered, but less customizable.

**Consequences:**
- ✅ Zero build step, zero dependencies.
- ✅ Easy to modify and extend.
- ⚠️ Not suitable for production UI (no routing, no state management).

---

## 🌐 ADR-016 — FastAPI over Flask/Django

**Context:** We needed an HTTP API for the evaluation system.

**Decision:** **FastAPI** with pydantic models and automatic OpenAPI/Swagger docs.

**Justification:**
- 🎯 FastAPI provides **automatic validation** (pydantic), **automatic docs**
  (Swagger), and **async support** out of the box.
- 📝 Type hints are used for validation, not just documentation.
- ⚡ Performance is comparable to Flask, better than Django for APIs.

**Alternatives rejected:**
- ❌ **Flask:** rejected — no automatic validation, no automatic docs.
- ❌ **Django:** rejected — overkill for an API, heavy ORM we don't need.
- ⚠️ **Starlette:** considered, but FastAPI adds pydantic integration for free.

**Consequences:**
- ✅ Automatic validation, docs, and type safety.
- ✅ Fast, async-ready.
- ⚠️ Pydantic models must be defined separately from C++ bindings.

---

## 🧪 ADR-017 — GoogleTest over Catch2

**Context:** We needed a C++ unit testing framework.

**Decision:** **GoogleTest v1.15.2** via FetchContent.

**Justification:**
- 🏆 GoogleTest is the **industry standard** for C++ testing (used by LLVM,
  Chromium, TensorFlow).
- 📝 `TEST()` macro is simple and readable.
- 📦 FetchContent integration is clean (no system dependency).

**Alternatives rejected:**
- ⚠️ **Catch2:** considered — single-header, but GoogleTest is more widely known.
- ⚠️ **doctest:** considered — lighter, but less feature-rich.
- ❌ **Boost.Test:** rejected — heavy dependency.

**Consequences:**
- ✅ Industry standard, well-documented.
- ✅ Clean FetchContent integration.
- ⚠️ Adds ~10s to CMake configure time.

---

## 📝 ADR-018 — One commit per module policy

**Context:** We needed a git history that reflects the modular architecture.

**Decision:** Each module (M1–M10) is committed in a **single commit** with a
descriptive message. No squashing, no rebasing across modules.

**Justification:**
- 📚 The git history **mirrors the architecture**: each commit is a module.
- 🔍 Easy to `git bisect` or `git revert` a specific module.
- 📝 Commit messages document what each module adds.

**Alternatives rejected:**
- ❌ **Feature branches per module:** rejected — we're solo-developing; branches
  add overhead.
- ❌ **Squash all into one commit:** rejected — loses architectural history.

**Consequences:**
- ✅ Clean, readable git history.
- ✅ Easy to revert or bisect a module.
- ⚠️ Commits are large (all files for a module).

---

## 🔗 ADR-019 — Register base classes before derived classes in pybind11

**Context:** pybind11 throws `generic_type: type "MockProvider" referenced
unknown base type "ProviderAdapter"` if the base class is not registered first.

**Decision:** Always register **base classes before derived classes** in
`python_bindings.cpp`. Enforce this via code review.

**Justification:**
- 🎯 pybind11 requires base classes to be registered before derived classes.
- 🐛 This is a pybind11 limitation, not a design choice.

**Alternatives rejected:**
- ❌ **No inheritance in bindings:** rejected — we need `ProviderAdapter` interface.
- ⚠️ **Separate modules:** considered, but adds complexity.

**Consequences:**
- ✅ Bindings work correctly.
- ⚠️ Order matters; easy to break if someone reorders registrations.

---

## 🧪 ADR-020 — ≥3 tests per module + regression suite

**Context:** We needed a testing strategy that ensures quality without
over-testing.

**Decision:** Each module has **≥3 unit tests** (C++ and/or Python) plus a
**regression suite** that runs deterministically.

**Justification:**
- 🎯 3 tests is the **minimum** to cover: happy path, error path, edge case.
- 🔄 Regression suite ensures determinism (same input → same output).
- 📋 This policy is enforced by code review.

**Alternatives rejected:**
- ❌ **100% coverage:** rejected — diminishing returns, not all code is testable.
- ❌ **No minimum:** rejected — leads to untested modules.

**Consequences:**
- ✅ Consistent quality across modules.
- ✅ Regression suite catches non-determinism.
- ⚠️ Some modules have more tests than needed (over-testing).

---

## ⚠️ ADR-021 — -Werror mandatory (zero warnings)

**Context:** We needed to ensure code quality and catch potential bugs early.

**Decision:** All C++ code is compiled with `-Wall -Wextra -Wpedantic -Werror`.
**Zero warnings allowed**.

**Justification:**
- 🐛 Warnings are often **precursors to bugs** (unused variables, implicit
  conversions, etc.).
- 🛡️ `-Werror` forces developers to fix warnings immediately, not "later".
- 📋 This policy is enforced by the build system (Makefile).

**Alternatives rejected:**
- ❌ **Warnings allowed:** rejected — leads to warning fatigue and missed bugs.
- ❌ **Selective -Werror:** rejected — inconsistent, hard to enforce.

**Consequences:**
- ✅ High code quality, fewer bugs.
- ✅ Consistent across all modules.
- ⚠️ Sometimes requires `[[maybe_unused]]` for intentionally unused fields.

---

## 🔑 ADR-022 — API keys via environment variables only

**Context:** We needed to manage API keys for OpenAI, Anthropic, Google without
hardcoding them.

**Decision:** `ConfigManager::load_from_env()` reads keys from **environment
variables** (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`). No keys
in code, no keys in configs, no keys in logs.

**Justification:**
- 🔐 Environment variables are the **12-factor app** standard for secrets.
- 🛡️ Keys are not versioned, not logged, not exported in reports.
- 🎯 Simple to configure (`.env` file or shell export).

**Alternatives rejected:**
- ❌ **Config file with keys:** rejected — risks accidental commit.
- ❌ **Key management service (AWS Secrets Manager, etc.):** rejected — overkill
  for a library; caller's responsibility.
- ❌ **Hardcoded keys:** rejected — security risk.

**Consequences:**
- ✅ Secure, no keys in code.
- ✅ Simple to configure.
- ⚠️ Keys must be set before running (no defaults).

---

## 📊 Summary of trade-offs

| Decision | ✅ Gave us | ⚠️ Cost us |
|----------|-----------|-----------|
| 🚀 C++ hot path | 47x speed | Two-language build |
| 🔗 pybind11 | Clean bindings | Compile time |
| 🧩 Deterministic rules | Auditable verdicts | Manual rule authoring |
| 📊 Word-overlap metrics | Fast, cheap | No semantic understanding |
| 🔗 SHA-256 chained audit | Tamper-evident | In-memory only |
| 💾 In-memory storage | Fast, simple | No persistence |
| 🎭 Mock provider first | Deterministic tests | No real API testing |
| ⏱️ Remove std::async | Cross-platform | No real timeouts |
| 🏛️ Minimal ontology | Fast, simple | No complex constraints |
| 🪣 Token bucket | Burst-friendly | No exact timestamps |
| 🧭 Smart router | Flexible | Hardcoded estimates |
| 🛑 Kill switch | Safety | Manual threshold tuning |
| 📏 Conformal stub | Stable interface | No real guarantees |
| 🖥️ Minimal HTML | Simple demo | Not production UI |
| 🌐 FastAPI | Auto docs, validation | Pydantic duplication |
| 🧪 GoogleTest | Industry standard | CMake configure time |
| 📝 One commit per module | Clean history | Large commits |
| 🔗 Base-before-derived | Working bindings | Order matters |
| 🧪 ≥3 tests + regression | Consistent quality | Some over-testing |
| ⚠️ -Werror | High quality | [[maybe_unused]] noise |
| 🔑 Env vars for keys | Secure | No defaults |

---

<p align="center">
  <em>These decisions reflect our priorities as of 2026-12-02. As the system
  evolves, some decisions will be revisited. When they are, update this document
  and add a new ADR rather than modifying existing ones.</em>
</p>
