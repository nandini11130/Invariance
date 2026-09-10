# Invariant — OMS ↔ WMS Governance & Remediation Tower

Zero-Trust integration control tower that diagnoses stuck OMS→WMS orders,
proposes RFC 6902 patches (grounded via a catalog/topology knowledge base and
an Infosys Topaz-style reasoning fabric), and enforces deterministic
risk-based governance: zero-touch auto-replay for low-risk fixes, dual-key
maker-checker quarantine for anything touching quantity/price/routing, and a
SHA-256 hash-chained audit ledger for every mutation.

## Run it

```powershell
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

Open http://127.0.0.1:8000/ — pick a scenario card to trigger a NACK and
watch the pipeline (Topaz diagnosis → RFC 6902 diff → risk score →
auto-replay or maker-checker sign-off → SHA-256 audit entry).

## Project layout (skeleton — in progress)

```
backend/
  main.py            FastAPI app skeleton: /api/health, /api/scenarios (more endpoints next)
  schemas.py          Pydantic v2 data contracts (JsonPatchOperation, RiskTier, WMS intake schema, ...)
  policy_engine.py     Deterministic JSON-pointer risk scoring (never LLM-decided)
  catalog.py           DuckDB in-memory ground-truth store: SKU/UOM, node topology, postal directory
  reasoner.py           LLM reasoning abstraction (instructor + OpenAI, deterministic fallback)
  idempotency.py        OrderID+NodeID+RevisionID hash guard (409 ghost-allocation conflicts)
  audit_ledger.py        SHA-256 hash-chained audit ledger + chain verification
  scenarios.py           3 demo NACK scenarios (postal/GREEN, node/AMBER, UOM/RED)
  requirements.txt        fastapi, uvicorn, pydantic, jsonpatch, duckdb, instructor, openai
frontend/
  Next.js (React) + Tailwind CSS skeleton — dashboard UI (diff viewer, risk badges) to be built next
```

## Run it

```powershell
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

```powershell
cd frontend
npm install
npm run dev
```

## Status

Skeleton stage: backend boots with health/scenario endpoints, frontend renders a placeholder
page. Triage/dry-run/auto-replay/approval/audit endpoints and the full dashboard UI are next.
