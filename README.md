<p align="center">
  <img alt="AI EVAL NeSyOps banner" src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,20,24&height=200&section=header&text=AI%20EVAL%20NeSyOps&fontSize=48&fontColor=ffffff&animation=fadeIn&desc=Neural%20metrics%20%C2%B7%20Symbolic%20verification%20%C2%B7%20Audit%20trail&descSize=18&descAlignY=72" />
</p>

<h3 align="center">🧠 An evaluation framework for LLM systems — where <b>neural scores</b> meet <b>symbolic verification</b> and a <b>tamper-evident audit trail</b></h3>

<p align="center">
  <a href="https://github.com/rafaelcontente/AI-EVAL-NeSyOps/actions"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/rafaelcontente/AI-EVAL-NeSyOps/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=ci" /></a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img alt="C++" src="https://img.shields.io/badge/C%2B%2B-20-00599C?style=for-the-badge&logo=cplusplus&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge" />
</p>

<p align="center">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img alt="pybind11" src="https://img.shields.io/badge/pybind11-C%2B%2B%20%E2%86%94%20Python-7B1FA2?style=flat-square" />
  <img alt="MCP" src="https://img.shields.io/badge/MCP-multi--provider-1E90FF?style=flat-square" />
  <img alt="Audit" src="https://img.shields.io/badge/Audit-SHA--256%20chain-2EA44F?style=flat-square" />
  <img alt="EU AI Act" src="https://img.shields.io/badge/EU%20AI%20Act-risk%20classification-D62828?style=flat-square" />
</p>

<p align="center">
  <a href="#-quick-start"><b>Quick start</b></a> ·
  <a href="#-architecture"><b>Architecture</b></a> ·
  <a href="#-supervision"><b>Supervision</b></a> ·
  <a href="#-api"><b>API</b></a> ·
  <a href="#-validation"><b>Validation</b></a> ·
  <a href="#-roadmap"><b>Roadmap</b></a>
</p>

---

> [!IMPORTANT]
> **Status in one sentence:** the evaluation pipeline, rule engine, audit chain, API and tooling are **covered by automated tests and CI**, but the **performance figures were measured on one laptop and are not yet independently reproduced**, and the **compliance helpers support documentation — they do not certify compliance**. Details: [`EVALUATIONS.md`](EVALUATIONS.md) · [`VALIDATIONS.md`](VALIDATIONS.md) · [`THREAT_MODEL.md`](THREAT_MODEL.md).

## ✨ Highlights

### 🧩 Symbolic verification
Hard and soft **rules** and an **ontology** (transitive class hierarchies, domain/range constraints) run next to neural scores. Every violation carries a human-readable explanation.

### 🧠 Meta-cognition
The system reports whether it knows: `CONFIDENT`, `UNCERTAIN` or `DONT_KNOW`, with **conformal prediction** for calibrated confidence.

### 🛡️ Production supervision
**Kill switch**, **drift detection** and an append-only **SHA-256 audit chain** turn an evaluation run into something you can show to a reviewer.

### ⚡ C++20 hot path
Rule evaluation and auditing run in C++ and are exposed to Python through **pybind11**. Provider calls go through libcurl adapters with fallback and routing.

---

## 📚 Table of contents

<details>
<summary><b>Click to expand</b></summary>

- [The problem](#-the-problem)
- [Project status](#-project-status)
- [Architecture](#-architecture)
- [Repository layout](#-repository-layout)
- [Quick start](#-quick-start)
- [Example](#-example)
- [Supervision](#-supervision)
- [Multi-provider routing](#-multi-provider-routing)
- [API](#-api)
- [MCP server](#-mcp-server)
- [Compliance support](#-compliance-support)
- [Benchmarks](#-benchmarks)
- [Validation](#-validation)
- [Known limitations](#-known-limitations)
- [Roadmap](#-roadmap)
- [Reproducibility](#-reproducibility)
- [Contributing](#-contributing)
- [References](#-references)

</details>

---

## 🎯 The problem

Most LLM evaluation tools return a **score**. When a model hallucinates or makes a bad decision, a score does not tell you *why*, and it is not something you can hand to an auditor.

NeSyOps answers three questions for every evaluation:

| Question | Answer you get |
|---|---|
| **What** did the system decide? | A verdict (e.g. `APPROVE`) plus confidence |
| **Why** is it right or wrong? | Rule and ontology violations with explanations |
| **Can I prove it later?** | An immutable, hash-chained audit entry |

---

## 🚦 Project status

| Component | State | Notes |
|---|---|---|
| `TestRunner` + provider adapters | ![tested](https://img.shields.io/badge/-tested-2ea44f?style=flat-square) | Real libcurl adapters, no mock data in the adapter layer. |
| `RuleEngine` (hard / soft rules) | ![tested](https://img.shields.io/badge/-tested-2ea44f?style=flat-square) | Deterministic; violations carry explanations. |
| Ontology validation | ![tested](https://img.shields.io/badge/-tested-2ea44f?style=flat-square) | Transitive hierarchies, domain/range constraints. |
| `ConfidenceAssessor` + conformal prediction | ![partial](https://img.shields.io/badge/-implemented-F4A300?style=flat-square) | Coverage depends on calibration data quality; see [limitations](#-known-limitations). |
| `AuditChain` | ![tested](https://img.shields.io/badge/-tested-2ea44f?style=flat-square) | SHA-256 hash chaining; JSON/CSV export with integrity hash. |
| `KillSwitch` + drift detection | ![tested](https://img.shields.io/badge/-tested-2ea44f?style=flat-square) | Triggers on error rate, violations, latency spikes, embedding drift. |
| EU AI Act / GDPR helpers | ![support](https://img.shields.io/badge/-documentation%20support-1E90FF?style=flat-square) | Risk classification, PII detection, model cards. Not a certification. |
| FastAPI dashboard + MCP server | ![functional](https://img.shields.io/badge/-functional-1E90FF?style=flat-square) | See [API](#-api) and [MCP server](#-mcp-server). |
| Benchmarks | ![not reproduced](https://img.shields.io/badge/-single%20machine-F4A300?style=flat-square) | Hot path only; see [Benchmarks](#-benchmarks). |

<!-- TODO: adjust each state so it matches what is actually true today. -->

---

## 🧩 Architecture

```mermaid
flowchart LR
    Q["❓ question + context"] --> P

    subgraph P["🧭 Perception"]
        TR["TestRunner"]
        MCP["MCP multi-provider<br/>OpenAI · Anthropic · Gemini<br/>Mistral · Groq · Ollama"]
        TR --> MCP
    end

    subgraph K["📚 Knowledge"]
        ONT["Ontology"]
        GD["Golden Dataset"]
    end

    subgraph R["🧩 Reasoning"]
        RE["RuleEngine<br/>hard + soft rules"]
        CA["ConfidenceAssessor<br/>conformal prediction"]
    end

    subgraph S["👁️ Supervision"]
        DR["Drift detection"]
        KS{{"🛑 KillSwitch"}}
        AC[("🔗 AuditChain<br/>SHA-256")]
    end

    P --> R
    K --> R
    R --> S
    S --> OUT["✅ decision · confidence ·<br/>meta-state · explanation · audit entry"]

    classDef perc fill:#14213d,stroke:#1E90FF,color:#d6e8ff;
    classDef know fill:#1d2b12,stroke:#2ea44f,color:#d9ffd9;
    classDef reas fill:#2a1f3d,stroke:#7B1FA2,color:#ead6ff;
    classDef sup fill:#2b0f12,stroke:#D62828,color:#ffd6d6;
    class TR,MCP perc
    class ONT,GD know
    class RE,CA reas
    class DR,KS,AC sup
```

The supervision layer sits **after** reasoning and wraps every evaluation, so a failed rule, a drift alarm or a latency spike can stop a run and is always recorded.

Design rationale: [`ARCHITECTURE.md`](ARCHITECTURE.md) · [`DECISIONS.md`](DECISIONS.md).

---

## 🗂️ Repository layout

```
.
├── src/                        # C++20 core + Python orchestration (ai_eval package, MCP server)
├── tests/                      # Unit and regression tests (C++ and Python)
├── examples/                   # Usage examples
├── ui/                         # Dashboard frontend
├── scripts/                    # Helper scripts
├── .github/                    # CI workflows
├── ARCHITECTURE.md             # System design
├── DECISIONS.md                # Design decisions
├── EVALUATIONS.md              # Evaluation methodology
├── VALIDATIONS.md              # Validation results
├── THREAT_MODEL.md · SECURITY.md
├── DEPLOY.md · RUNBOOK.md      # Deployment and operations
├── CASE_STUDY.md               # Worked case study
├── config.example.json         # Providers, routing, thresholds, kill-switch limits
├── .env.example                # API keys template
├── claude_mcp_config.json      # Sample MCP client configuration
├── CMakeLists.txt · Makefile   # Build
├── Dockerfile · docker-compose.yml
└── pyproject.toml · requirements.txt
```

---

## 🚀 Quick start

**Requirements:** Python 3.12, CMake, Ninja, a C++20 compiler, OpenSSL and libcurl. macOS or Linux.

| Goal | Command |
|---|---|
| 📦 Install Python dependencies | `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` |
| 🔧 Install system tools (macOS) | `brew install cmake ninja clang-format openssl` |
| 🔧 Install system tools (Debian/Ubuntu) | `sudo apt install cmake ninja-build clang-format libssl-dev libcurl4-openssl-dev` |
| 🏗️ Build C++ library and bindings | `make all` |
| ✅ Run the full test suite | `make test` |
| 🌐 Start the dashboard on :8000 | `make serve` |
| 🐳 Run with Docker | `docker-compose up -d ai-eval-prod` |

```bash
git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
cd AI-EVAL-NeSyOps

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env              # add your provider API keys (never commit this file)
cp config.example.json config.json

make all && make serve
```

> [!TIP]
> Start with a **single provider** (Ollama needs no API key) to check the pipeline end to end, then enable routing across providers in `config.json`.

Production deployment: [`DEPLOY.md`](DEPLOY.md) · [`RUNBOOK.md`](RUNBOOK.md).

---

## 💡 Example

```python
from ai_eval.pipeline import NeSyPipeline

pipeline = NeSyPipeline(domain="finance")
result = pipeline.evaluate(
    question="Should we approve this loan?",
    context=["Credit score: 720", "Income: 3000 EUR/month"],
    expected_answer="APPROVE",
)

print(result["decision"])     # APPROVE
print(result["confidence"])   # 0.87
print(result["meta_state"])   # CONFIDENT
print(result["audit_size"])   # 1
```

Each call appends one entry to the audit chain. Read it from `/api/audit` or export it as JSON/CSV.

---

## 👁️ Supervision

| Mechanism | What it watches | Action |
|---|---|---|
| 🛑 **KillSwitch** | Error rate, rule violations, latency spikes | Stops the run automatically |
| 📈 **Drift detection** | Cosine distance on embeddings, data-distribution shift | Raises an alarm before quality degrades silently |
| 🔗 **AuditChain** | Every evaluation | Appends a SHA-256 hash-chained entry; altering any past entry breaks the chain |
| 🧠 **Meta-cognition** | Confidence and rule outcomes | Labels the answer `CONFIDENT` / `UNCERTAIN` / `DONT_KNOW` |

> [!NOTE]
> The audit chain is **tamper-evident**, not tamper-proof: it shows that history was changed, it does not stop someone with write access from changing it. For stronger guarantees, anchor the chain head in an external system.

---

## 🌍 Multi-provider routing

Supported providers: **OpenAI · Anthropic · Google Gemini · Mistral · Groq · Ollama (local)**.

| Feature | Detail |
|---|---|
| 🔄 Fallback | Automatic fallback chain with retry logic |
| ⚖️ Routing | `Cost`, `Quality`, `Latency` or `Balanced` strategies |
| 🏊 Pooling | Blocking connection pool with least-loaded routing |
| 📊 Limits | Per-provider token counting and rate limiting |
| 🔌 Adapters | libcurl, real HTTP calls |

Models, latency and pricing change often, so they are **not** listed here. Set them in `config.json` and check each provider's documentation.

---

## 🌐 API

Start the server with `make serve`. Swagger UI is at `/docs`.

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Health check |
| `/api/evaluate` | POST | Run a full evaluation |
| `/api/audit` | GET | Read the audit chain |
| `/api/compliance` | GET | AI Act / GDPR status |

```bash
curl -X POST http://localhost:8000/api/evaluate \
  -H "Content-Type: application/json" \
  -d '{"question": "Should we approve this loan?", "context": ["Credit score: 720"], "expected_answer": "APPROVE"}'
```

<!-- TODO: confirm the request body matches the real schema. -->

---

## 🤖 MCP server

An official **Model Context Protocol** server exposes evaluations to Claude Desktop, Cursor and VS Code, so you can run neuro-symbolic checks from your coding assistant.

- Sample client config: [`claude_mcp_config.json`](claude_mcp_config.json)
- Full setup: `src/python/ai_eval/mcp/README.md`

---

## 📋 Compliance support

| Helper | What it does |
|---|---|
| 🇪🇺 **EU AI Act** | Risk classification: `UNACCEPTABLE` / `HIGH` / `LIMITED` / `MINIMAL` |
| 🔒 **GDPR** | PII detection in payloads |
| 📄 **Model cards** | Standardised documentation generation |
| 📤 **Audit export** | JSON / CSV with integrity hash |

> [!WARNING]
> These helpers **support documentation and review**. Using them does not make a system compliant, and the output is not legal advice. Risk classification depends on the real use case and must be confirmed by qualified people.

---

## ⚡ Benchmarks

Measured on a **MacBook Air M1, 16 GB RAM, 10,000 evaluations**:

| Metric | Result |
|---|---|
| Latency p50 / p95 / p99 | 0.12 ms / 0.34 ms / 0.89 ms |
| Throughput | 8,347 req/s |
| Memory footprint | 47 MB |
| Audit chain overhead | +0.03 ms per evaluation |

> [!CAUTION]
> These numbers cover the **NeSyOps hot path only** (rules, confidence, audit). They **exclude LLM provider latency**, which is typically hundreds of milliseconds and dominates end-to-end time. They come from **one machine** and have not been independently reproduced.

<!-- TODO: link the benchmark script, add `make bench`, and state what the "47x faster than pure Python" claim compares. Remove it if it cannot be reproduced. -->

---

## ✅ Validation

### Automated checks (CI on every push)

- [x] C++ builds with `-Wall -Wextra -Wpedantic -Werror`, with ASan in debug
- [x] Formatting enforced: `clang-format` (C++) and `black` (Python)
- [x] Every module has unit tests plus at least one regression test
- [x] Python lint clean
- [x] Audit chain integrity checked after export

Run locally: `make test` · `make regression` · `make lint`. The current test count is shown by CI, not hard-coded here.

### What is **not** validated

<!-- TODO: keep only the items that are really still open, and add the ones that are missing. -->
- [ ] Conformal coverage on data from your own domain (guarantees assume calibration data resembles production data)
- [ ] End-to-end latency and cost across providers under real load
- [ ] Independent reproduction of the benchmark figures
- [ ] Rule and ontology quality for domains other than the bundled examples
- [ ] Legal review of the compliance classifications

---

## ⚠️ Known limitations

- **Rules are only as good as their authors.** The engine checks what you encode; it does not discover missing rules.
- **Conformal guarantees are conditional.** Coverage holds when calibration and production data are exchangeable.
- **Tamper-evident, not tamper-proof** audit chain (see [Supervision](#-supervision)).
- **Compliance helpers are aids**, not certification.
- **Provider behaviour changes.** Models are updated by vendors; re-run your golden dataset regularly.
- **Platforms:** macOS and Linux only; Windows is not supported.

---

## 🗺️ Roadmap

<!-- TODO: replace with your real plans. These are suggestions. -->
- [ ] Reproducible benchmark script (`make bench`) and published methodology
- [ ] Publish and document the Python package on PyPI
- [ ] Anchor audit-chain heads in an external store
- [ ] Ontology and rule packs for more domains
- [ ] Cross-provider evaluation report with confidence intervals

---

## 🔁 Reproducibility

- Pin dependencies (`requirements.lock`, `uv.lock`) alongside any published numbers.
- Report the **commit hash, provider, model version and seeds** with every result.
- Export the audit chain and keep its integrity hash with your report.
- CI runs the full suite on every push and pull request.

---

## 🤝 Contributing

1. Fork the repository and create a feature branch.
2. Write tests first (at least 3 per new component, plus a regression test).
3. Run `make format` and `make lint`.
4. Run `make all` and `make test`; both must pass with zero warnings.
5. Use conventional commit messages and open a pull request.

| Command | Action |
|---|---|
| `make build` | Build the C++ library and Python bindings |
| `make test` | Run all C++ and Python tests |
| `make regression` | Run only the regression suite |
| `make format` | clang-format + black |
| `make lint` | Check formatting without changing files |
| `make serve` | Start the FastAPI dashboard on :8000 |
| `make clean` | Remove build artifacts |

To report a vulnerability, follow [`SECURITY.md`](SECURITY.md).

---

## 📖 References

<!-- TODO: confirm and complete this list with the sources you actually rely on. -->
- Vovk, Gammerman, Shafer. *Algorithmic Learning in a Random World.* Springer, 2005 (conformal prediction).
- Angelopoulos, Bates. *A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification.* 2021.
- Regulation (EU) 2024/1689 — the EU Artificial Intelligence Act.
- Regulation (EU) 2016/679 — GDPR.
- Mitchell et al. *Model Cards for Model Reporting.* FAT*, 2019.
- Model Context Protocol specification — <https://modelcontextprotocol.io>.
- Besold et al. *Neural-Symbolic Learning and Reasoning: A Survey and Interpretation.* 2021.

---

## 📄 License

Released under the [MIT License](LICENSE.md).

> [!WARNING]
> Evaluation results are **evidence to support a decision, not a guarantee**. Do not rely on this framework as the only safeguard for high-stakes decisions (credit, health, legal, safety) without human oversight and independent review.

<p align="center">
  <img alt="footer" src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,20,24&height=100&section=footer" />
</p>

<p align="center"><b>Built to answer one question honestly: when an AI decides, can you show why — and prove it later?</b></p>
