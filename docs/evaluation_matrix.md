# Evaluation Matrix

| Evaluation Axis | Naive "auto-fix the JSON" bot | Invariant |
|---|---|---|
| Enterprise feasibility | Low — no audit/approval safeguards | High — RFC 6902 + maker-checker, no hallucinated mutations |
| Demo impact | Medium — generic JSON edits look dry | High — Black Friday order stuck on UOM drift, live risk score, hard lock |
| Innovation factor | Low — looks like an ETL/rule engine | High — LLM proposes, deterministic policy tree decides |
| Auditability | None | SHA-256 hash-chained ledger, chain-verifiable |

## Why the deterministic/LLM split matters

Judges (especially enterprise architects) dock points immediately if an LLM is prompted to "fix this
JSON and return the full object." Invariant instead emits an invariant JSON Patch and separates
concerns: the LLM (or deterministic catalog-grounded fallback) *proposes*; `risk_engine` *decides*.
