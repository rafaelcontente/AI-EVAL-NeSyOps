# AI EVAL NeSyOps

> Your AI made a decision. Can it explain *why*? Can you prove it to an auditor?

**Neuro-symbolic evaluation framework that turns opaque AI systems into auditable, explainable, production-grade pipelines.**

C++20 hot path · Python orchestration · FastAPI dashboard · 208 tests · 0 warnings.

---

## Who is this for?

- **AI engineers** shipping LLM products who need more than *"it looks right"*
- **Compliance teams** facing EU AI Act deadlines
- **CTOs** who can't tell regulators *"we use a black box"*

## Why it exists

Most AI evaluation tools give you a score. A single number. A vibe.

When your model hallucinates, you don't need a score — you need a **verdict**, a **reason**, and an **audit trail** you can show a regulator, a customer, or your own future self.

NeSyOps fuses neural metrics (faithfulness, relevancy, toxicity) with symbolic verification (rule engines, ontologies, formal constraints) and supervision (drift detection, kill switches, immutable SHA-256 audit chains). Every decision is explainable. Every failure is traceable.

## Run it in 30 seconds

    git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
    cd AI-EVAL-NeSyOps
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    make all && make serve

Open **http://localhost:8000** — the dashboard is live.

## See it work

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

## Where to read more

- **Architecture** — diagram above + source in `src/core/`
- **API reference** — `http://localhost:8000/docs` (auto-generated Swagger)
- **Live examples** — `examples/demo.py`
- **Build targets** — run `make help` or read the `Makefile`

---

<p align="center">
  <em>Not a framework for evaluating AI. A framework for <strong>defending</strong> AI.</em>
</p>
