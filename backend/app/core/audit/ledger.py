"""SHA-256 hash-chained, tamper-evident audit ledger."""
import hashlib
import json
from datetime import datetime, timezone
from typing import List

from app.models.schemas import AuditRecord

_GENESIS_HASH = "0" * 64
_chain: List[AuditRecord] = []


def append_entry(
    order_id: str,
    approver_id: str,
    approver_role: str,
    justification: str,
    patch_applied: list[dict],
) -> AuditRecord:
    prev_hash = _chain[-1].entry_hash if _chain else _GENESIS_HASH
    timestamp = datetime.now(timezone.utc).isoformat()
    payload = json.dumps(
        {
            "order_id": order_id,
            "approver_id": approver_id,
            "approver_role": approver_role,
            "justification": justification,
            "patch_applied": patch_applied,
            "timestamp": timestamp,
        },
        sort_keys=True,
    )
    entry_hash = hashlib.sha256((prev_hash + payload).encode()).hexdigest()

    record = AuditRecord(
        seq=len(_chain) + 1,
        order_id=order_id,
        approver_id=approver_id,
        approver_role=approver_role,
        justification=justification,
        patch_applied=patch_applied,
        prev_hash=prev_hash,
        entry_hash=entry_hash,
        timestamp=timestamp,
    )
    _chain.append(record)
    return record


def get_chain() -> List[AuditRecord]:
    return list(_chain)


def verify_chain() -> bool:
    prev_hash = _GENESIS_HASH
    for record in _chain:
        payload = json.dumps(
            {
                "order_id": record.order_id,
                "approver_id": record.approver_id,
                "approver_role": record.approver_role,
                "justification": record.justification,
                "patch_applied": record.patch_applied,
                "timestamp": record.timestamp,
            },
            sort_keys=True,
        )
        expected = hashlib.sha256((prev_hash + payload).encode()).hexdigest()
        if expected != record.entry_hash or record.prev_hash != prev_hash:
            return False
        prev_hash = record.entry_hash
    return True
