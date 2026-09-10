"""Deterministic, catalog-grounded RFC 6902 patch proposals and application helpers.

Used as the demo-safe fallback when no LLM credentials are configured, and as
the shared `apply_patch` helper used by the preflight dry-run.
"""
from typing import List, Optional, Tuple

import jsonpatch

from app.core.catalog.store import lookup_node, lookup_postal, lookup_sku
from app.core.rag.retriever import retrieve
from app.models.patch_models import JsonPatchOperation


def apply_patch(original_payload: dict, patch: List[JsonPatchOperation]) -> dict:
    patch_list = [op.model_dump(by_alias=True, exclude_none=True) for op in patch]
    return jsonpatch.apply_patch(original_payload, patch_list, in_place=False)


def _cite_rule(query: str, fallback: str) -> str:
    """Grounds the citation in the RAG index; falls back to the raw catalog rule text."""
    hits = retrieve(query, top_k=1)
    if hits and hits[0].score > 0:
        return f"{hits[0].text} (RAG similarity {hits[0].score:.2f})"
    return fallback


def propose_deterministic(order_id: str, payload: dict, nack_reason: str) -> Tuple[str, List[dict], Optional[str], float]:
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
            rule_cited = _cite_rule(f"{nack_reason} {sku}", rule["rule_ref"])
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
            rule_cited = _cite_rule(
                f"{nack_reason} {city}",
                f"Postal Directory Lookup: city '{city}' matched to sanitized PIN {rule['sanitized_zip']}.",
            )
            root_cause = f"Shipping postal code failed carrier validation for city '{city}'; normalized via postal directory."

    elif "NODE_INACTIVE" in nack_reason:
        curr_node = payload.get("fulfillment_node_id")
        rule = lookup_node(curr_node) if curr_node else None
        if rule and rule["fallback_node_id"]:
            patch_ops = [{"op": "replace", "path": "/fulfillment_node_id", "value": rule["fallback_node_id"]}]
            rule_cited = _cite_rule(
                f"{nack_reason} {curr_node}",
                f"Topology Routing Table: node {curr_node} is {rule['status']}; rerouted to {rule['fallback_node_id']}.",
            )
            root_cause = f"Fulfillment node '{curr_node}' is decommissioned/inactive; order must be rerouted to an active node."

    confidence = 0.94 if patch_ops else 0.2
    return root_cause, patch_ops, rule_cited, confidence

