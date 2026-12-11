# AI EVAL NeSyOps

**Neuro-symbolic evaluation for LLM systems: neural metrics, symbolic verification, and an auditable decision trail.**

[![CI](https://github.com/rafaelcontente/AI-EVAL-NeSyOps/actions/workflows/ci.yml/badge.svg)](https://github.com/rafaelcontente/AI-EVAL-NeSyOps/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE.md)
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![C++](https://img.shields.io/badge/C%2B%2B-20-blue?logo=cplusplus&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)

<!-- TODO: replace the static badges with real ones once confirmed (tests count, versions). Keep one source of truth: pyproject.toml / CMakeLists.txt. -->

[Problem](#the-problem) · [How it works](#how-it-works) · [Quick start](#quick-start) · [Example](#example) · [API](#api) · [MCP](#mcp-server) · [Benchmarks](#benchmarks) · [Docs](#documentation) · [Contributing](#contributing)

---

## The problem

Most LLM evaluation tools return a **score**. When a model hallucinates or makes a bad decision, a score does not tell you *why*, and it is not something you can show to an auditor.

NeSyOps combines neural metrics with **symbolic verification** (rules and ontologies) and **production supervision**. Each evaluation produces a **verdict**, a **human-readable reason** and an **audit record**.

## How it works

| Layer | Components | Purpose |
|---|---|---|
| **Perception** | `TestRunner`, MCP multi-provider adapters | Run the same tests against any supported LLM provider |
| **Knowledge** | Ontology, Golden Dataset | Ground truth and domain constraints |
| **Reasoning** | `RuleEngine`, `ConfidenceAssessor` | Hard and soft rules checked deterministically next to neural scores |
| **Supervision** | Drift detection, `KillSwitch`, `AuditChain` | Detect regressions, stop unsafe runs, keep a tamper-evident log |

```
 question + context
        │
        ▼
 ┌─────────────┐   ┌──────────────┐   ┌───────────────┐   ┌──────────────┐
 │ Perception  │──▶│  Knowledge   │──▶│   Reasoning   │──▶│ Supervision  │
 │ (providers) │   │ (ontology +  │   │ (rules +      │   │ (drift, kill │
 │             │   │  golden set) │   │  confidence)  │   │  switch,audit│
 └─────────────┘   └──────────────┘   └───────────────┘   └──────────────┘
                                                                  │
                                                                  ▼
                                          decision · confidence · explanation · audit entry
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full design and [DECISIONS.md](DECISIONS.md) for the reasoning behind key choices.

## Features

**Evaluation and verification**
- Hard rules (must hold) and soft rules (weighted) alongside neural scores
- Ontology validation with transitive class hierarchies and domain/range constraints
- Conformal prediction for calibrated confidence
- Meta-cognition states: `CONFIDENT`, `UNCERTAIN`, `DONT_KNOW`
- Every rule violation carries a human-readable explanation

**Production safety**
- Append-only audit trail with SHA-256 hash chaining (tamper-evident)
- Kill switch triggered by error rate, rule violations or latency spikes
- Drift detection using cosine distance on embeddings and distribution-shift checks
- Audit export to JSON and CSV with an integrity hash

**Performance and integration**
- C++20 hot path exposed to Python through pybind11
- Connection pooling with least-loaded routing
- Smart router with Cost, Quality, Latency and Balanced strategies
- Provider adapters over libcurl with automatic fallback and retry
- MCP server for Claude Desktop, Cursor and VS Code

**Compliance support**
- EU AI Act risk classification (`UNACCEPTABLE` / `HIGH` / `LIMITED` / `MINIMAL`)
- PII detection in payloads (GDPR-oriented)
- Model card generation

> The compliance features help you *document and check* a system. They are not legal advice and do not make a system compliant on their own.

### Supported providers

OpenAI · Anthropic · Google Gemini · Mistral · Groq · Ollama (local)

Models, latency and pricing change often, so they are not listed here. Configure them in `config.example.json` and check each provider's own documentation.

## Quick start

### Requirements

- Python 3.12 <!-- TODO: confirm against pyproject.toml -->
- CMake, Ninja, a C++20 compiler, OpenSSL and libcurl
- macOS or Linux

### Option 1: from source (development)

```bash
git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
cd AI-EVAL-NeSyOps

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# macOS
brew install cmake ninja clang-format openssl
# Debian/Ubuntu: sudo apt install cmake ninja-build clang-format libssl-dev libcurl4-openssl-dev

cp .env.example .env              # add your provider API keys
cp config.example.json config.json

make all
make serve                        # dashboard at http://localhost:8000
```

### Option 2: Docker

```bash
git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
cd AI-EVAL-NeSyOps
cp .env.example .env
docker-compose up -d ai-eval-prod
```

Production notes are in [DEPLOY.md](DEPLOY.md) and [RUNBOOK.md](RUNBOOK.md).

### Option 3: Python package

```bash
pip install ai-eval-nesyops
```

<!-- TODO: keep this option only if the package is published on PyPI. -->

### Configuration

| File | Purpose |
|---|---|
| `.env` | Provider API keys and secrets (never commit this file) |
| `config.json` | Providers, routing strategy, thresholds, kill-switch limits |

## Example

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

Each call appends one entry to the audit chain. Fetch the chain from `/api/audit` or export it as JSON/CSV.

## API

Start the server with `make serve`. Interactive docs (Swagger UI) are at `/docs`.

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

## MCP server

An MCP server lets you run evaluations from Claude Desktop, Cursor or VS Code. A sample client configuration is in [`claude_mcp_config.json`](claude_mcp_config.json); full details are in `src/python/ai_eval/mcp/README.md`.

## Benchmarks

Measured on a MacBook Air M1 (16 GB RAM), 10,000 evaluations:

| Metric | Result |
|---|---|
| Latency p50 / p95 / p99 | 0.12 ms / 0.34 ms / 0.89 ms |
| Throughput | 8,347 req/s |
| Memory footprint | 47 MB |
| Audit chain overhead | +0.03 ms per evaluation |

These numbers measure the **NeSyOps hot path only** (rules, confidence, audit). They do **not** include LLM provider latency, which is typically hundreds of milliseconds and dominates end-to-end time.

<!-- TODO: state what exactly the 47x C++ vs Python comparison measures, link the benchmark script, and add a "make bench" command so readers can reproduce it. Remove the per-provider cost chart: it compares unrelated things. -->

## Quality gates

- C++ builds with `-Wall -Wextra -Wpedantic -Werror`, with ASan in debug builds
- Formatting enforced with `clang-format` (C++) and `black` (Python)
- Every module ships with unit tests and at least one regression test
- CI runs on every push and pull request

Run the suite locally with `make test`. The current test count is shown by CI, not hard-coded here.

## Project layout

```
src/            C++ core and Python orchestration
tests/          Unit and regression tests
examples/       Usage examples
ui/             Dashboard
scripts/        Helper scripts
.github/        CI workflows
```

## Documentation

| Document | Content |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design |
| [DECISIONS.md](DECISIONS.md) | Design decisions |
| [EVALUATIONS.md](EVALUATIONS.md) | Evaluation methodology |
| [VALIDATIONS.md](VALIDATIONS.md) | Validation results |
| [THREAT_MODEL.md](THREAT_MODEL.md) · [SECURITY.md](SECURITY.md) | Security |
| [DEPLOY.md](DEPLOY.md) · [RUNBOOK.md](RUNBOOK.md) | Deployment and operations |
| [CASE_STUDY.md](CASE_STUDY.md) | Worked case study |
| [CHANGELOG.md](CHANGELOG.md) | Release history |

## Contributing

1. Fork the repository and create a feature branch
2. Write tests first (at least 3 per new component, plus a regression test)
3. Run `make format` and `make lint`
4. Run `make all` and `make test`; both must pass with zero warnings
5. Use conventional commit messages
6. Open a pull request

| Command | Action |
|---|---|
| `make build` | Build the C++ library and Python bindings |
| `make test` | Run all C++ and Python tests |
| `make regression` | Run only the regression suite |
| `make format` | Run clang-format and black |
| `make lint` | Check formatting without changing files |
| `make serve` | Start the FastAPI dashboard on port 8000 |
| `make clean` | Remove build artifacts |

To report a vulnerability, follow [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE.md](LICENSE.md).

---

Built by [Rafael Contente](https://github.com/rafaelcontente). *Not a framework for evaluating AI. A framework for defending it.*
