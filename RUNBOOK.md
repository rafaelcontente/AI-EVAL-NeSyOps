# 🚨 AI EVAL NeSyOps — Operational Runbook

<p align="center">
  <img src="https://img.shields.io/badge/Audience-SRE%20%2F%20Ops-ef4444?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Severity-Critical%20Paths-f59e0b?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Last%20Updated-2026--12--02-3b82f6?style=for-the-badge"/>
</p>

> **Purpose:** This document allows any engineer to install, operate, monitor, and debug AI EVAL NeSyOps without depending on the original author.
> If the system is on fire, start at **Section 6 (Error Signals)**.

**Version:** 1.0.0 · **Last updated:** 2026-12-02 · **Maintainer:** Rafael Contente

---

## 📋 1. Prerequisites

### 1.1 Hardware
- **CPU:** x86_64 or ARM64 (Apple Silicon tested)
- **RAM:** 8 GB minimum, 16 GB recommended
- **Disk:** 500 MB free space

### 1.2 Software
- **OS:** macOS 14+, Ubuntu 22.04+, Debian 12+
- **Python:** 3.12+ (strict requirement for pybind11 ABI)
- **CMake:** ≥ 3.20
- **Ninja:** ≥ 1.11 (build system)
- **OpenSSL:** ≥ 1.1 (for SHA-256 audit chaining)
- **Git:** ≥ 2.30

### 1.3 Network
- Outbound HTTPS (443) to `api.openai.com`, `api.anthropic.com`, `generativelanguage.googleapis.com` (only if using real providers).
- Inbound TCP (8000) for the FastAPI dashboard.

---

## 🛠️ 2. Installation & Build

    # 1. Clone repository
    git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
    cd AI-EVAL-NeSyOps

    # 2. Create and activate virtual environment
    python3 -m venv .venv
    source .venv/bin/activate

    # 3. Install Python dependencies
    pip install --upgrade pip
    pip install -r requirements.txt

    # 4. Build C++ core and Python bindings
    make all

    # 5. Verify installation (208 tests must pass)
    make test

**Success criteria:** `make test` outputs `100% tests passed` and `0 warnings`.

---

## 🔑 3. Environment Variables & Secrets

The system reads API keys at startup. **Never commit these to git.**

| Variable | Required? | Description | Example |
|----------|-----------|-------------|---------|
| `OPENAI_API_KEY` | No* | OpenAI API key for GPT-3.5/4 | `sk-proj-...` |
| `ANTHROPIC_API_KEY` | No* | Anthropic API key for Claude | `sk-ant-...` |
| `GOOGLE_API_KEY` | No* | Google API key for Gemini | `AIza...` |
| `PYTHONHASHSEED` | Yes | **Must be 42** for deterministic runs | `42` |
| `PYTHONDONTWRITEBYTECODE` | Yes | Prevents `.pyc` pollution | `1` |

*Required only if using real LLM providers. The system works fully offline with `MockProvider`.

**How to set (Linux/macOS):**

    export OPENAI_API_KEY="sk-proj-..."
    export PYTHONHASHSEED=42
    export PYTHONDONTWRITEBYTECODE=1

**How to set (Docker/Compose):**
Add to `environment:` block in `docker-compose.yml`.

---

## ▶️ 4. Execution

### 4.1 Start the API Dashboard (Interactive Mode)

    make serve

This starts Uvicorn on `http://0.0.0.0:8000`.
- Dashboard UI: `http://localhost:8000/`
- Swagger API Docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/health`

### 4.2 Run Batch Evaluations (Headless Mode)

    python3 examples/demo.py

Or for large-scale batch processing:

    python3 examples/benchmark.py --n-evals 10000 --seed 42

### 4.3 Stop the System

- **Graceful:** Press `Ctrl+C` in the terminal running `make serve`.
- **Emergency (KillSwitch):** If the system is misbehaving, the internal `KillSwitch` will auto-halt evaluations if error rates exceed thresholds. To manually trigger: call `POST /api/kill` (if exposed) or restart the process.

---

## 📡 5. Monitoring & Health Checks

### 5.1 Health Endpoint

    curl -s http://localhost:8000/api/health | python3 -m json.tool

**Expected response:**

    {
      "modules": 9,
      "audit_entries": 142,
      "lineage_nodes": 142,
      "status": "healthy",
      "timestamp": "2026-12-02T14:30:00Z"
    }

**Alert if:** `status` != `"healthy"` or `audit_entries` stops growing during active load.

### 5.2 Audit Chain Integrity

Periodically verify the audit chain has not been tampered with:

    python3 -c "
    import sys; sys.path.insert(0, 'build')
    from ai_eval.pipeline import NeSyPipeline
    p = NeSyPipeline()
    # In production, load exported chain here
    print('Audit size:', p.audit.size)
    "

### 5.3 Logs

The system uses Python's standard `logging` module.
- **Level:** `INFO` by default. Set `LOG_LEVEL=DEBUG` for verbose tracing.
- **Location:** stdout/stderr. In production, pipe to `journald`, `syslog`, or a log aggregator (Datadog, ELK).

---

## 🚨 6. Error Signals & Alerting

These are the critical states the system can enter. **Know them by heart.**

| Signal | Severity | Meaning | Immediate Action |
|--------|----------|---------|------------------|
| `KillSwitch.state == TRIGGERED` | 🔴 **P1** | Error rate > 10% or latency p99 > 5s | **STOP** all traffic. Investigate root cause. Do NOT reset until fixed. |
| `DriftStatus == CRITICAL` | 🔴 **P1** | Embedding AND data drift exceeded | Halt evaluations. Check if upstream model was updated or data source changed. |
| `AuditChain.verify_integrity() == False` | 🔴 **P1** | Audit log tampered or corrupted | **SECURITY INCIDENT.** Isolate system. Forensic analysis required. |
| `MetaState == DONT_KNOW` | 🟠 **P2** | System lacks confidence to decide | Route to human review queue. Check if rules/ontology are outdated. |
| `MetaState == UNCERTAIN` | 🟡 **P3** | Symbolic inconsistency detected | Review recent rule changes. Check ontology for missing classes. |
| Provider 5xx / Timeout | 🟡 **P3** | Upstream LLM failure | FallbackHandler should auto-retry. If all fail, KillSwitch may trigger. |

---

## 🔧 7. Troubleshooting

### 7.1 Common Issues

| Symptom | Probable Cause | Diagnostic Command | Fix |
|---------|----------------|--------------------|-----|
| `make all` fails with `ld: symbol(s) not found` | C++ sources missing from CMakeLists | Check `CMakeLists.txt` for `.cpp` files | Run `python3 scripts/fix_cmake.py` or manually add missing sources |
| `ImportError: _ai_eval_core` | pybind11 bindings not built | `ls build/_ai_eval_core*.so` | Run `make clean && make all` |
| API returns 500 on `/api/evaluate` | Unhandled exception in pipeline | Check stderr logs for traceback | Verify `MockProvider` is loaded; check if API keys are valid if using real providers |
| High latency (>100ms p99) | Network issue to provider OR GC pause | `curl -w "%{time_total}" http://localhost:8000/api/health` | If health is fast, issue is provider-side. Enable `RateLimiter` to throttle. |
| Audit chain size = 0 after evals | Pipeline not appending to chain | Check `NeSyPipeline.evaluate()` code | Ensure `self.audit.append(...)` is called in the pipeline loop |
| `ComplianceReport` shows `rgpd_compliant: false` | PII detected in payload | Check `question` and `context` for emails/phones | Redact PII before sending to `/api/evaluate` |

### 7.2 Deep Debugging

If standard troubleshooting fails:

1. **Enable debug logging:**
       export LOG_LEVEL=DEBUG
       make serve

2. **Run with AddressSanitizer (memory leaks/corruption):**
       mkdir build-debug && cd build-debug
       cmake .. -DCMAKE_BUILD_TYPE=Debug
       make -j8
       ./ai_eval_tests

3. **Profile Python overhead:**
       python3 -m cProfile -o profile.stats examples/benchmark.py --n-evals 1000
       snakeviz profile.stats

---

## ⏪ 8. Rollback & Recovery

### 8.1 Code Rollback

If a deployment introduces a bug:

    # 1. Identify last good commit
    git log --oneline -10

    # 2. Revert
    git revert <bad-commit-hash>
    git push origin main

    # 3. Rebuild and restart
    make clean && make all
    make serve

### 8.2 State Recovery

The system is **stateless by design** (in-memory). If the process crashes:
1. **Audit Chain:** Lost unless exported. **Best practice:** Export audit chain to JSON/CSV every N evaluations using `AuditExporter`.
2. **Golden Datasets:** Reload from source JSON/CSV on startup.
3. **Lineage Graph:** Rebuild from scratch; lineage is append-only and can be replayed from audit logs.

**Recovery command (after crash):**

    # Restart service
    systemctl restart ai-eval-nesyops  # or docker-compose up -d

    # Verify health
    curl http://localhost:8000/api/health

---

## 📞 9. Contacts & Escalation

### 9.1 Severity Levels

- **P1 (Critical):** System down, data breach, audit chain compromised, KillSwitch triggered. **Response time: 15 mins.**
- **P2 (High):** Degraded performance, high drift, frequent DONT_KNOW states. **Response time: 1 hour.**
- **P3 (Medium):** Non-critical bugs, UI glitches, single provider failure (fallback working). **Response time: 4 hours.**
- **P4 (Low):** Documentation typos, feature requests. **Response time: Next sprint.**

### 9.2 Escalation Matrix

| Role | Name | Contact | Escalate When |
|------|------|---------|---------------|
| **On-Call SRE** | [Name] | [PagerDuty/Slack] | P1/P2 incidents, system down |
| **AI/ML Engineer** | [Name] | [Slack #ai-ops] | Drift CRITICAL, model degradation, rule failures |
| **Security Lead** | [Name] | [Slack #security] | Audit chain tampering, PII leak, API key exposure |
| **Project Maintainer** | Rafael Contente | [GitHub Issues] | Architecture decisions, unresolved P1/P2 |

### 9.3 Incident Reporting

For P1/P2 incidents, file a report in `[Incident Management Tool]` with:
- Timestamp of detection
- Affected component (e.g., `KillSwitch`, `AuditChain`)
- Steps taken to mitigate
- Root cause (post-mortem)

---

<p align="center">
  <em>A runbook is only as good as its last update.<br/>
  If you fix a bug not listed here, add it. If you find a gap, open a PR.</em>
</p>

<p align="center">
  <strong>Rafael Contente</strong><br/>
  <a href="https://github.com/rafaelcontente/AI-EVAL-NeSyOps">github.com/rafaelcontente/AI-EVAL-NeSyOps</a>
</p>
