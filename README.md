# Invariant — OMS ↔ WMS Governance & Remediation Tower

Zero-trust integration control tower that diagnoses stuck OMS→WMS orders, proposes RFC 6902
patches (grounded via a DuckDB catalog/topology knowledge base and an LLM reasoning fabric with a
deterministic fallback), and enforces deterministic risk-based governance: zero-touch auto-replay
for low-risk fixes, dual-key maker-checker quarantine for anything touching quantity/price/routing,
and a SHA-256 hash-chained audit ledger for every mutation.

See [docs/architecture.md](docs/architecture.md) for the pipeline diagram and design rationale,
[docs/pitch_script.md](docs/pitch_script.md) for the 3-minute demo script, and
[docs/evaluation_matrix.md](docs/evaluation_matrix.md) for the judging angle.

For a non-technical, step-by-step setup + demo walkthrough, see [INSTRUCTIONS.md](INSTRUCTIONS.md).

## Prerequisites

- Python 3.11+ (tested on 3.13)
- Node.js 18+ (tested with Next.js 16, which requires Node 18.18+)
- Git

## Clone

```powershell
git clone https://github.com/Infosys-EAIS-CRL-AI-Hackathon/GitHappens_Bangalore_EmpID_1415586.git
cd GitHappens_Bangalore_EmpID_1415586
```

## Install & run

Backend (FastAPI):

```powershell
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend (Next.js), in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 — pick a scenario card (or go straight to `/demo/autonomous-fix` or
`/demo/high-risk-block`) to trigger a NACK and watch the pipeline: patch proposal → risk score →
auto-replay or maker-checker sign-off → SHA-256 audit entry. The backend also serves interactive
API docs at http://127.0.0.1:8000/docs.

### Optional: environment variables

Copy `.env.example` to `.env` in `backend/` if you want to set `OPENAI_API_KEY` (enables the real
LLM/agent patch proposer instead of the deterministic fallback) or override `CORS_ORIGINS`:

```powershell
cd backend
Copy-Item ..\.env.example .env
```

For the frontend, create `frontend/.env.local` if the backend isn't on the default
`http://127.0.0.1:8000`:

```
NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000
```

Without `OPENAI_API_KEY` set, the app still runs end-to-end using the deterministic,
catalog-grounded fallback — no key is required for the demo.

## Project layout

```
backend/
  app/
    main.py                        FastAPI app entrypoint, registers all routers
    config.py                      Env-driven settings (CORS origins, OPENAI_API_KEY / USE_LLM)
    api/
      routes_ingest.py             GET /api/health, GET /api/scenarios
      routes_patch.py              POST /api/triage — patch proposal + risk scoring
      routes_risk.py               POST /api/risk/evaluate — standalone risk scoring
      routes_replay.py             POST /api/dry-run, POST /api/auto-replay
      routes_maker_checker.py      POST /api/approve-and-reprocess, POST /api/idempotency-check
      routes_audit.py              GET /api/audit-log
    core/
      patch_proposer/              LLM client (instructor+OpenAI) + deterministic grounded fallback
      risk_engine/                 Path invariants, tier thresholds, and the scorer (never LLM-decided)
      idempotency/                 OrderID+NodeID+RevisionID hash guard (409 ghost-allocation conflicts)
      preflight/                   Pydantic dry-run validation against the mock WMS intake schema
      maker_checker/               Dual-key approver roles + quarantine gate
      audit/                       SHA-256 hash-chained ledger + chain verification
      catalog/                     DuckDB store loading SKU/UOM, node topology, postal data from /mock_data
    models/                        Pydantic v2 contracts (patch ops, risk, WMS schema, requests/responses)
    data/scenarios.py              3 demo NACK scenarios (postal/GREEN, node/AMBER, UOM/RED)
  tests/                           pytest suite for risk_engine, idempotency, patch_proposer, maker_checker
  requirements.txt, pyproject.toml, Dockerfile

frontend/
  src/
    app/                           Next.js App Router: /, /demo/autonomous-fix, /demo/high-risk-block
    components/
      Dashboard/                  Shared dashboard shell (scenario picker, triage, replay/approve flow)
      ArchitectureVisualizer/     Live pipeline stage highlighting
      InvestigationTimeline/      Step-by-step narrative: fail -> AI investigates/cites/proposes -> risk scored -> replay -> audit -> KPI
      BusinessImpact/             Order value unblocked + session KPI totals (orders remediated, value protected)
      PatchDiffViewer/            react-diff-viewer side-by-side original vs patched payload
      RiskScoreBadge/             Green/Amber/Red risk indicator
      PreflightResult/            "200 OK — Schema Validated" dry-run banner
      MakerCheckerPanel/          Role toggle, justification, Sign & Replay
      AuditLedger/                SHA-256 chain viewer
      ScenarioCard/               Demo scenario picker card
    lib/api.ts                     Typed fetch client for the FastAPI backend
    lib/timeline.ts                 Derives Investigation Timeline step statuses + order-value math
  package.json, Dockerfile

mock_data/
  catalog.json, dark_store_nodes.json, postal_directory.json   Ground-truth seed data (DuckDB source)
  poison_payloads/                                              Demo NACK trigger payloads
  wms_intake_schema.json                                        Reference copy of the mock WMS contract

docs/
  architecture.md, pitch_script.md, evaluation_matrix.md

docker-compose.yml, .env.example
```

## Wiring a real LLM

`app/core/patch_proposer/llm_client.py` is the single integration point. Set `OPENAI_API_KEY` and
the deterministic fallback in `rfc6902_builder.py` is bypassed automatically (`app/config.py`
flips `USE_LLM`); without credentials the pipeline still runs end-to-end for demos using
catalog-grounded rules.

## Tests

```powershell
cd backend
python -m pytest -q
```

## Contributing / pushing changes

This repo has two branches: `main` (stable) and `feature/full-app` (active development). Standard
workflow:

```powershell
git checkout feature/full-app
git add -A
git commit -m "Describe your change"
git push origin feature/full-app
```

To promote `feature/full-app` into `main`:

```powershell
git checkout main
git merge feature/full-app
git push origin main
git checkout feature/full-app
```
