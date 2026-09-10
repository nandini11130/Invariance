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

## Backend layout

See [README.md](../README.md#project-layout) for the full `backend/app/` module map.
