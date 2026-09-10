"""LLM reasoning abstraction. Emits a strictly-typed RFC 6902 patch proposal.

Uses `instructor` + OpenAI structured outputs when OPENAI_API_KEY is set;
otherwise falls back to a deterministic, catalog-grounded reasoner so the
full pipeline still runs end-to-end for demos without network/API access.
"""
import os
from typing import List, Optional, Tuple

from catalog import lookup_node, lookup_postal, lookup_sku

_USE_LLM = bool(os.environ.get("OPENAI_API_KEY"))


def _deterministic_reason(order_id: str, payload: dict, nack_reason: str) -> Tuple[str, List[dict], Optional[str], float]:
    """Grounded, rule-based patch proposal used when no LLM credentials are configured."""
    patch_ops: List[dict] = []
    rule_cited: Optional[str] = None
    root_cause = f"Downstream WMS rejected order {order_id}: {nack_reason}."

    if "INVALID_UOM" in nack_reason:
        line = payload["lines"][0]
        sku = line["sku"]
        rule = lookup_sku(sku)
        if rule:
            patch_ops = [
                {"op": "replace", "path": "/lines/0/uom", "value": rule["each_uom"]},
                {"op": "replace", "path": "/lines/0/quantity", "value": line["quantity"] * rule["case_multiplier"]},
            ]
            rule_cited = rule["rule_ref"]
            root_cause = (
                f"Line 0 was submitted in case-pack UOM '{line['uom']}' but the WMS intake schema for "
                f"SKU {sku} requires each-level units; the physical inventory count must be exploded "
                f"by the catalog case multiplier before re-drive."
            )

    elif "INVALID_ZIP" in nack_reason:
        city = payload.get("shipping_address", {}).get("city")
        rule = lookup_postal(city) if city else None
        if rule:
            patch_ops = [{"op": "replace", "path": "/shipping_address/postal_code", "value": rule["sanitized_zip"]}]
            rule_cited = f"Postal Directory Lookup: city '{city}' matched to sanitized PIN {rule['sanitized_zip']}."
            root_cause = f"Shipping postal code failed carrier validation for city '{city}'; normalized via postal directory."

    elif "NODE_INACTIVE" in nack_reason:
        curr_node = payload.get("fulfillment_node_id")
        rule = lookup_node(curr_node) if curr_node else None
        if rule and rule["fallback_node_id"]:
            patch_ops = [{"op": "replace", "path": "/fulfillment_node_id", "value": rule["fallback_node_id"]}]
            rule_cited = f"Topology Routing Table: node {curr_node} is {rule['status']}; rerouted to {rule['fallback_node_id']}."
            root_cause = f"Fulfillment node '{curr_node}' is decommissioned/inactive; order must be rerouted to an active node."

    confidence = 0.94 if patch_ops else 0.2
    return root_cause, patch_ops, rule_cited, confidence


def propose_patch(order_id: str, payload: dict, nack_reason: str) -> Tuple[str, List[dict], Optional[str], float]:
    if _USE_LLM:
        try:
            return _llm_reason(order_id, payload, nack_reason)
        except Exception:
            # Never let a flaky LLM call break the demo; fall back to deterministic grounding.
            pass
    return _deterministic_reason(order_id, payload, nack_reason)


def _llm_reason(order_id: str, payload: dict, nack_reason: str) -> Tuple[str, List[dict], Optional[str], float]:
    import instructor
    from openai import OpenAI

    from schemas import NackTriageResponse

    client = instructor.from_openai(OpenAI())
    result = client.chat.completions.create(
        model="gpt-4o-mini",
        response_model=NackTriageResponse,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an OMS-to-WMS integration diagnostician. Given a NACK reason and the "
                    "original order payload, propose the minimal RFC 6902 JSON Patch that fixes the "
                    "rejection. Never rewrite the full object; only emit targeted patch operations."
                ),
            },
            {
                "role": "user",
                "content": f"order_id={order_id}\nnack_reason={nack_reason}\npayload={payload}",
            },
        ],
    )
    patch_ops = [op.model_dump(by_alias=True, exclude_none=True) for op in result.proposed_patch]
    return result.root_cause_analysis, patch_ops, result.referenced_catalog_rule, result.confidence_score
