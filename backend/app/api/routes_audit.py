"""SHA-256 audit ledger query endpoint."""
from fastapi import APIRouter

from app.core.audit import ledger as audit_ledger

router = APIRouter(prefix="/api", tags=["audit"])


@router.get("/audit-log")
async def audit_log():
    return {"chain_valid": audit_ledger.verify_chain(), "entries": audit_ledger.get_chain()}
