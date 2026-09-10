"""Mock downstream event cache: guards against duplicate/ghost re-drives."""
from app.core.idempotency.hash_guard import fingerprint

_seen: dict[str, str] = {}


def check_and_register(order_id: str, node_id: str | None, revision_id: str | None) -> tuple[bool, str, str]:
    """Returns (conflict, message, fingerprint). Registers the fingerprint if no conflict."""
    node_id = node_id or "UNKNOWN-NODE"
    revision_id = revision_id or "0"
    fp = fingerprint(order_id, node_id, revision_id)

    if fp in _seen:
        return True, (
            f"409 Invariant Conflict: potential ghost allocation detected. Order {order_id} at node "
            f"{node_id} (revision {revision_id}) was already committed downstream."
        ), fp

    _seen[fp] = "COMMITTED"
    return False, "No prior commitment found for this order/node/revision.", fp
