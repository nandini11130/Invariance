"""OrderID+NodeID+RevisionID fingerprinting."""
import hashlib


def fingerprint(order_id: str, node_id: str, revision_id: str) -> str:
    raw = f"{order_id}|{node_id}|{revision_id}"
    return hashlib.sha256(raw.encode()).hexdigest()
