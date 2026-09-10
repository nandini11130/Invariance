"""Dual-key quarantine gate: validates an approval request before replay."""
from fastapi import HTTPException

from app.core.maker_checker.roles import is_valid_role


def enforce_maker_checker(approver_role: str, justification: str) -> None:
    if not is_valid_role(approver_role):
        raise HTTPException(
            status_code=403,
            detail="Dual-key approval requires role: IntegrationManager or FulfillmentDirector.",
        )
    if not justification.strip():
        raise HTTPException(status_code=400, detail="Audit justification is required for maker-checker sign-off.")
