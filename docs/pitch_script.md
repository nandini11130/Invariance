# Invariant — 3-Minute Demo Script

## 0:00 – 0:35 — The bleeding pain point

Every Black Friday, millions of dollars in orders get stuck between e-commerce storefronts and
warehouse systems. When an OMS sends a case-pack instead of individual units, the downstream WMS
throws a silent NACK. Support teams either spend hours manually editing raw JSON payloads — risking
multi-million-dollar double-shipments — or orders miss their same-day SLA. Invariant solves this with
deterministic governance and RFC 6902 auto-remediation.

## 0:35 – 1:20 — Demo 1: the autonomous zero-touch fix (`/demo/autonomous-fix`)

- Trigger scenario: truncated postal code.
- Invariant proposes an RFC 6902 patch: `[{"op":"replace","path":"/shipping_address/postal_code","value":"560100"}]`.
- Risk score: ~15/100 (GREEN).
- Pre-flight dry run passes, auto-replay fires with no human in the loop.

## 1:20 – 2:20 — Demo 2: the high-risk block, the clincher (`/demo/high-risk-block`)

- Trigger scenario: bundle SKU UOM drift — 1 case-pack must explode into 12 each-level units.
- The reasoner proposes the patch, but the deterministic engine flags it: risk score 80 (RED —
  inventory state mutation).
- Hard lock: autonomous replay is denied. The UI demands dual-key maker-checker review.
- Toggle role to Fulfillment Director, enter an audit justification, hit **Sign & Replay**.
- Show the SHA-256 audit entry appear in the ledger with `chain_valid: true`.

## 2:20 – 3:00 — Architecture & business value close

"We don't trust an LLM to rewrite your core enterprise databases. We use it to propose surgical
diffs, validated against deterministic business invariants and cryptographic audit trails. Invariant
turns stuck orders into zero-touch recoveries while keeping enterprise compliance intact."
