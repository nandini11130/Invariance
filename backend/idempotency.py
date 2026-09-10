"""OrderID+NodeID+RevisionID hash guard to prevent double allocation / ghost shipments."""
import hashlib

_seen: dict[str, str] = {}


def _fingerprint(order_id: str, node_id: str, revision_id: str) -> str:
    raw = f"{order_id}|{node_id}|{revision_id}"
    return hashlib.sha256(raw.encode()).hexdigest()


def check_and_register(order_id: str, node_id: str | None, revision_id: str | None) -> tuple[bool, str, str]:
    """Returns (conflict, message, fingerprint). Registers the fingerprint if no conflict."""
    node_id = node_id or "UNKNOWN-NODE"
    revision_id = revision_id or "0"
    fp = _fingerprint(order_id, node_id, revision_id)

    if fp in _seen:
        return True, (
            f"409 Invariant Conflict: potential ghost allocation detected. Order {order_id} at node "
            f"{node_id} (revision {revision_id}) was already committed downstream."
        ), fp

    _seen[fp] = "COMMITTED"
    return False, "No prior commitment found for this order/node/revision.", fp
