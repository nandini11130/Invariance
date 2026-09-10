"""Patch proposal endpoint: diagnoses a NACK and proposes an RFC 6902 patch."""
import jsonpatch
from fastapi import APIRouter, HTTPException

from app.core.audit.summarizer import summarize_for_approval
from app.core.patch_proposer import propose_patch
from app.core.patch_proposer.rfc6902_builder import apply_patch
from app.core.risk_engine.scorer import evaluate_patch_risk
from app.models.patch_models import JsonPatchOperation
from app.models.schemas import NackTriageResponse, TriageRequest

router = APIRouter(prefix="/api", tags=["patch"])


@router.post("/triage", response_model=NackTriageResponse)
async def triage_nack(request: TriageRequest):
    root_cause, patch_ops, rule_cited, confidence, agent_trace = propose_patch(
        request.order_id, request.original_payload, request.nack_reason
    )

    if not patch_ops:
        raise HTTPException(status_code=422, detail="No grounded remediation could be proposed for this NACK reason.")

    parsed_patch = [JsonPatchOperation(**op) for op in patch_ops]
    policy_eval = evaluate_patch_risk(parsed_patch)

    try:
        patched_preview = apply_patch(request.original_payload, parsed_patch)
    except jsonpatch.JsonPatchException:
        patched_preview = None

    suggested_justification = None
    if policy_eval.requires_maker_checker:
        suggested_justification = summarize_for_approval(root_cause, parsed_patch, policy_eval)

    return NackTriageResponse(
        order_id=request.order_id,
        root_cause_analysis=root_cause,
        proposed_patch=parsed_patch,
        confidence_score=confidence,
        referenced_catalog_rule=rule_cited,
        policy=policy_eval,
        original_payload=request.original_payload,
        patched_preview=patched_preview,
        suggested_justification=suggested_justification,
        agent_trace=agent_trace,
    )
