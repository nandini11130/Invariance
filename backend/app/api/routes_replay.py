"""Pre-flight dry-run + zero-touch auto-replay (GREEN-tier only)."""
from fastapi import APIRouter, HTTPException

from app.core.audit import ledger as audit_ledger
from app.core.idempotency.cache_store import check_and_register
from app.core.preflight.schema_dry_run import run_dry_run
from app.core.risk_engine.scorer import evaluate_patch_risk
from app.models.schemas import AutoReplayRequest, DryRunRequest, DryRunResult

router = APIRouter(prefix="/api", tags=["replay"])


@router.post("/dry-run", response_model=DryRunResult)
async def dry_run(request: DryRunRequest):
    return run_dry_run(request.order_id, request.original_payload, request.patch)


@router.post("/auto-replay")
async def auto_replay(request: AutoReplayRequest):
    """Zero-touch path: only permitted for GREEN-tier patches."""
    policy_eval = evaluate_patch_risk(request.patch)
    if policy_eval.requires_maker_checker:
        raise HTTPException(
            status_code=403,
            detail=f"Risk score {policy_eval.risk_score} requires dual-key maker-checker approval; auto-replay denied.",
        )

    conflict, conflict_message, _ = check_and_register(request.order_id, request.node_id, request.revision_id)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict_message)

    dry_run_result = run_dry_run(request.order_id, request.original_payload, request.patch)

    record = audit_ledger.append_entry(
        order_id=request.order_id,
        approver_id="SYSTEM",
        approver_role="AutonomousZeroTouch",
        justification="Auto-replayed: risk score below GREEN threshold, no approval required.",
        patch_applied=[op.model_dump(by_alias=True, exclude_none=True) for op in request.patch],
    )

    return {"status": "REPLAYED", "dry_run": dry_run_result, "audit_entry": record}
