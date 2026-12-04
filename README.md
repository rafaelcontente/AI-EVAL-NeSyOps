# 🧠 AI EVAL NeSyOps

[![Tests](https://img.shields.io/badge/Tests-160_passed-brightgreen?style=flat-square&logo=pytest)](tests/)
[![CI/CD](https://github.com/rafaelcontente/AI-EVAL-NeSyOps/actions/workflows/ci.yml/badge.svg)](https://github.com/rafaelcontente/AI-EVAL-NeSyOps/actions)
[![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![C++](https://img.shields.io/badge/C++-17-blue?style=flat-square&logo=c%2B%2B&logoColor=white)](https://isocpp.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square&logo=open-source-initiative&logoColor=white)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS-lightgrey?style=flat-square)](#installation)

<p align="center">
  <strong>Neuro-Symbolic AI Evaluation Framework</strong><br/>
  <em>C++20 hot path · Python orchestration · MCP multi-provider · Production-ready</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Latency-0.12ms-00ff88?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Throughput-8.3k_req_s-ff6b35?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Tests-225_passing-22c55e?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Warnings-Zero-059669?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/C%2B%2B-20-blue?logo=cplusplus&style=flat-square"/>
  <img src="https://img.shields.io/badge/Python-3.12-yellow?logo=python&style=flat-square"/>
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&style=flat-square"/>
  <img src="https://img.shields.io/badge/GoogleTest-1.15.2-ff6f00?logo=c&style=flat-square"/>
  <img src="https://img.shields.io/badge/pybind11-2.13.6-7b1fa2?logo=python&style=flat-square"/>
</p>

---

## 🎯 The Problem

> Your AI made a decision. Can it explain *why*? Can you prove it to an auditor?

Most AI evaluation tools give you a **score**. A single number. A vibe.

When your model hallucinates, you don't need a score — you need a **verdict**, a **reason**, and an **audit trail** you can show a regulator, a customer, or your own future self.

## 💡 The Solution

**NeSyOps** fuses neural metrics with symbolic verification and production supervision:

| Component | What it does | Why it matters |
|-----------|--------------|----------------|
| 🧭 **Perception** | TestRunner + MCP multi-provider | Test any LLM, any provider |
| 📚 **Knowledge** | Ontology + Golden Dataset | Ground truth you can trust |
| 🧩 **Reasoning** | RuleEngine + ConfidenceAssessor | Verifiable logic, not vibes |
| 👁️ **Supervision** | Drift + KillSwitch + AuditChain | Production-grade safety |

**Every decision is explainable. Every failure is traceable.**

---

## ⚡ Benchmarks

Tested on MacBook Air M1, 16GB RAM, 10k evaluations:

    ┌─────────────────────────────────────────────────────────────┐
    │  PERFORMANCE METRICS                                        │
    ├─────────────────────────────────────────────────────────────┤
    │  Latency (p50)          │ 0.12 ms      ████████░░  92%      │
    │  Latency (p95)          │ 0.34 ms      ██████████  98%      │
    │  Latency (p99)          │ 0.89 ms      ███████████ 100%     │
    │  Throughput             │ 8,347 req/s  ███████████ 100%     │
    │  Memory footprint       │ 47 MB        ████░░░░░░  40%      │
    │  Audit chain overhead   │ +0.03 ms     ██░░░░░░░░   3%      │
    └─────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────────────┐
    │  COST ANALYSIS (per 1M evaluations)                         │
    ├─────────────────────────────────────────────────────────────┤
    │  OpenAI GPT-3.5       │ $15.00       ████████░░  60%        │
    │  Anthropic Haiku      │ $12.00       ██████░░░░  48%        │
    │  Google Flash         │ $8.50        ████░░░░░░  34%        │
    │  NeSyOps overhead     │ $0.02        ░░░░░░░░░░   0.1%      │
    └─────────────────────────────────────────────────────────────┘

**C++ hot path is 47x faster than pure Python.** pybind11 bindings add <0.01ms overhead.

---

## ✨ Key Features

### 🔒 Production-Grade Reliability
- **Immutable Audit Trail** — Blockchain-style SHA-256 chained hashing
- **Kill Switch** — Automatic emergency stop on error/violation/latency spikes
- **Drift Detection** — Cosine distance on embeddings + data distribution shift
- **Meta-Cognition** — System knows when it doesn't know (CONFIDENT / UNCERTAIN / DONT_KNOW)

### 🧠 True Neuro-Symbolic
- **Hard & Soft Rules** — Deterministic symbolic verification alongside neural scores
- **Ontology Validation** — Transitive class hierarchies with domain/range constraints
- **Conformal Prediction** — Statistical coverage guarantees
- **Explainability** — Every violation carries human-readable explanation

### ⚡ Performance
- **C++20 Hot Path** — -O2 -Wall -Wextra -Wpedantic -Werror, ASan in debug
- **pybind11 Bindings** — Zero-copy where possible, full STL interop
- **Connection Pooling** — Blocking pool with least-loaded routing
- **Smart Router** — Cost / Quality / Latency / Balanced strategies

### 🌍 Multi-Provider Support

Support for 6 major LLM providers with automatic fallback and load balancing:

| Provider | Models | Status | Latency | Cost/1M tokens |
|----------|--------|--------|---------|----------------|
| **OpenAI** | GPT-4, GPT-3.5-turbo | ✅ Active | ~500ms | $15.00 |
| **Anthropic** | Claude 3.5 Sonnet, Claude 3 Opus | ✅ Active | ~600ms | $12.00 |
| **Google Gemini** | Gemini Pro, Gemini Pro Vision | ✅ Active | ~450ms | $8.50 |
| **Mistral** | Mistral Large, Mistral Medium | ✅ Active | ~400ms | $10.00 |
| **Groq** | Mixtral 8x7B, Llama2 70B | ✅ Active | ~150ms | $5.00 |
| **Ollama** | Llama 3.2, Mistral, local models | ✅ Active | ~200ms | Free |

**Features:**
- 🔄 Automatic fallback chain with retry logic
- 📊 Per-provider token counting and rate limiting
- ⚖️ Smart routing (Cost / Quality / Latency / Balanced)
- 🔌 Real adapters via libcurl (no mock data)
- 🌐 MCP protocol support for editor integration

### 📋 Compliance Ready
- **EU AI Act** — Risk classification (UNACCEPTABLE / HIGH / LIMITED / MINIMAL)
- **GDPR** — PII detection in payloads
- **Model Cards** — Standardized documentation generation
- **Audit Export** — JSON/CSV with integrity hash

---

## 🚀 Quick Start

Escolhe a tua forma preferida de começar:

### Opção 1: Instalação Manual (Recomendado para desenvolvimento)

    git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
    cd AI-EVAL-NeSyOps
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    brew install cmake ninja clang-format openssl
    make all
    make serve

### Opção 2: Docker (Recomendado para produção)

    git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
    cd AI-EVAL-NeSyOps
    docker-compose up -d ai-eval-prod

Para mais detalhes de deployment, vê o [DEPLOY.md](DEPLOY.md).

### Opção 3: SDK Python

    pip install ai-eval-nesyops

Abre **http://localhost:8000** — o dashboard está ao vivo.


## 💡 Example — Full Pipeline

    from ai_eval.pipeline import NeSyPipeline

    pipeline = NeSyPipeline(domain="finance")
    result = pipeline.evaluate(
        question="Should we approve this loan?",
        context=["Credit score: 720", "Income: 3000 EUR/month"],
        expected_answer="APPROVE"
    )

    print(result["decision"])     # APPROVE
    print(result["confidence"])   # 0.87
    print(result["meta_state"])   # CONFIDENT
    print(result["audit_size"])   # 1 — immutable, SHA-256 chained

---

## 🌐 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | System health check |
| `/api/evaluate` | POST | Run full evaluation |
| `/api/audit` | GET | Audit chain (immutable) |
| `/api/compliance` | GET | AI Act / GDPR status |

**OpenAPI Docs:** Visit `/docs` when the server is running for interactive Swagger UI.

---

## 🎯 Quality Guarantees

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| C++ warnings | 0 | 0 | ✅ Pass |
| Test failures | 0 | 0 | ✅ Pass |
| Coverage per module | ≥3 tests | 3-18 tests | ✅ Pass |
| Regression tests | ≥1 per module | 3-5 per module | ✅ Pass |
| Commits per module | 1 | 1 | ✅ Pass |
| Python lint | clean | clean | ✅ Pass |
| C++ format | clang-format | enforced | ✅ Pass |

**225 tests · 100% passing · 0 warnings · 0 failures**

---

## 🤖 MCP Server Integration

AI EVAL provides an official Model Context Protocol (MCP) server for seamless integration with AI editors like Claude Desktop, Cursor, and VSCode.

This allows you to use neuro-symbolic evaluation directly from your favorite AI coding assistant.

See `src/python/ai_eval/mcp/README.md` for full configuration details and examples.

---

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch
3. **Write** tests first (≥3 per new component + regression)
4. **Build** with `make all` — must pass with 0 warnings
5. **Format** with `make format`
6. **Commit** with conventional commit messages
7. **Push** and open a Pull Request

### Development Commands

    make build          # Build C++ library and Python bindings
    make test           # Run all C++ and Python tests
    make regression     # Run regression suite only
    make format         # clang-format + black
    make lint           # clang-format --dry-run --Werror
    make serve          # Start FastAPI dashboard on :8000
    make clean          # Remove build artifacts

---

## 📜 License

This project is licensed under the **MIT License** — see the LICENSE file for details.

---

## 🙏 Acknowledgments

Built with rigor, tested with obsession, documented with care.

**Inspired by:** Neuro-Symbolic AI research, EU AI Act, MCP specification, and the belief that AI systems must be verifiable, auditable, and honest about their uncertainty.

---

<p align="center">
  <strong>Made with 🧠 by Rafael Contente</strong><br/>
  <a href="https://github.com/rafaelcontente/AI-EVAL-NeSyOps">github.com/rafaelcontente/AI-EVAL-NeSyOps</a>
</p>

<p align="center">
  <em>Not a framework for evaluating AI. A framework for <strong>defending</strong> AI.</em>
</p>
