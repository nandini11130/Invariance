"""Pre-flight schema dry-run against the mock downstream WMS intake contract."""
from typing import List

import jsonpatch
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.catalog.store import lookup_node
from app.core.patch_proposer.rfc6902_builder import apply_patch
from app.models.patch_models import JsonPatchOperation
from app.models.schemas import DryRunResult
from app.models.wms_schema import WMSIntakeSchema


def run_dry_run(order_id: str, original_payload: dict, patch: List[JsonPatchOperation]) -> DryRunResult:
    try:
        patched = apply_patch(original_payload, patch)
    except jsonpatch.JsonPatchException as exc:
        raise HTTPException(status_code=422, detail=f"Dry run failed: invalid patch path ({exc})") from exc

    try:
        WMSIntakeSchema.model_validate(patched)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422, detail=f"Dry run failed: schema invariant violated ({exc.error_count()} errors)"
        ) from exc

    node = lookup_node(patched.get("fulfillment_node_id", ""))
    if node and node["status"] != "ACTIVE":
        raise HTTPException(status_code=422, detail=f"Dry run failed: target node {node['node_id']} is not ACTIVE")

    return DryRunResult(
        status="PASS",
        validation_code=200,
        patched_payload=patched,
        message="Ephemeral pre-flight dry run succeeded. Schema invariants satisfied.",
    )
