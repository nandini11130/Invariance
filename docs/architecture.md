# Invariant — Architecture

## Pipeline

```
Incoming Poison NACK (OMS → WMS)
        │
        ▼
[ Catalog / Topology Ground Truth ]   mock_data/*.json via DuckDB (SKU-UOM, node status, postal directory)
        │
        ▼
[ RFC 6902 Patch Proposer ]           app/core/patch_proposer — LLM (instructor+OpenAI) or deterministic fallback
        │
        ▼
[ Deterministic Risk & Policy Engine ] app/core/risk_engine — path-based invariants -> GREEN/AMBER/RED
        │
        ├── GREEN  ──► Preflight Dry-Run ──► Zero-Touch Auto-Replay
        │
        └── AMBER/RED ──► Dual-Key Maker-Checker Quarantine
                                │
                                ▼
                     Signed Approval + SHA-256 Audit Digest
```

## Why this shape

- **The LLM never decides whether to auto-replay.** `app/core/patch_proposer` only *proposes* an RFC 6902
  patch; `app/core/risk_engine` scores it against fixed JSON-pointer invariants and is the sole authority
  on whether a patch can zero-touch replay or must be quarantined.
- **Every mutation is a diff, not a rewrite.** `jsonpatch` (RFC 6902) fails fast on invalid paths instead of
  letting a hallucinated full-object rewrite silently corrupt an order.
- **Idempotency guard.** `app/core/idempotency` hashes `OrderID+NodeID+RevisionID` to catch duplicate
  re-drives that could double-allocate inventory downstream.
- **Tamper-evident audit trail.** `app/core/audit` hash-chains every approved mutation
  (`H_n = SHA256(H_{n-1} + delta + signer_id)`), so any edited history breaks `chain_valid`.

## Solution workflow

```mermaid
flowchart TD
    A["Order fails\n(WMS returns NACK)"] --> B["AI investigates root cause\n(bounded agent: instructor + OpenAI tools)"]
    B --> C["AI cites grounding knowledge\n(RAG: catalog/topology/postal + knowledge_base docs)"]
    C --> D["AI proposes remediation\n(RFC 6902 JSON Patch)"]
    D --> E["Risk engine independently scores\n(regex path-map -> GREEN/AMBER/RED)"]

    E -->|"GREEN < 30"| F["Auto-approved\nzero-touch"]
    E -->|"AMBER/RED >= 30"| G["Quarantined\nMaker-Checker required"]

    G --> G1["Human reviews diff + AI-drafted justification"]
    G1 --> G2["Role + justification validated\n(IntegrationManager / FulfillmentDirector)"]
    G2 --> H

    F --> H["Idempotency check\n(OrderID+NodeID+RevisionID hash)"]
    H -->|"conflict"| X["409 Ghost Allocation blocked"]
    H -->|"ok"| I["Pre-flight dry-run\n(jsonpatch apply + Pydantic WMS schema validate)"]

    I -->|"fail"| Y["422 rejected, no mutation"]
    I -->|"pass"| J["Replay succeeds"]

    J --> K["Audit chain updated\n(SHA-256 hash-chained ledger)"]
    K --> L["Business KPI impact displayed\n(order value unblocked, time saved, session totals)"]

    style F fill:#14532d,color:#fff
    style G fill:#78350f,color:#fff
    style X fill:#7f1d1d,color:#fff
    style Y fill:#7f1d1d,color:#fff
    style L fill:#065f46,color:#fff
```

## Backend layout

See [README.md](../README.md#project-layout) for the full `backend/app/` module map.
