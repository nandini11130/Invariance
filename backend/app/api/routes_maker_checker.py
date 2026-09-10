"""Dual-key maker-checker approval + idempotency check endpoints."""
from fastapi import APIRouter, HTTPException

from app.core.audit import ledger as audit_ledger
from app.core.idempotency.cache_store import check_and_register
from app.core.maker_checker.quarantine import enforce_maker_checker
from app.core.preflight.schema_dry_run import run_dry_run
from app.models.schemas import ApprovalRequest, IdempotencyCheckRequest, IdempotencyResult

router = APIRouter(prefix="/api", tags=["maker-checker"])


@router.post("/idempotency-check", response_model=IdempotencyResult)
async def idempotency_check(request: IdempotencyCheckRequest):
    conflict, message, fp = check_and_register(request.order_id, request.node_id, request.revision_id)
    return IdempotencyResult(conflict=conflict, message=message, fingerprint=fp)


@router.post("/approve-and-reprocess")
async def approve_and_reprocess(request: ApprovalRequest):
    """Dual-key maker-checker path for AMBER/RED patches."""
    enforce_maker_checker(request.approver_role, request.justification)

    conflict, conflict_message, _ = check_and_register(request.order_id, request.node_id, request.revision_id)
    if conflict:
        raise HTTPException(status_code=409, detail=conflict_message)

    dry_run_result = run_dry_run(request.order_id, request.original_payload, request.patch)

    record = audit_ledger.append_entry(
        order_id=request.order_id,
        approver_id=request.approver_id,
        approver_role=request.approver_role,
        justification=request.justification,
        patch_applied=[op.model_dump(by_alias=True, exclude_none=True) for op in request.patch],
    )

    return {"status": "APPROVED_AND_REPLAYED", "dry_run": dry_run_result, "audit_entry": record}
