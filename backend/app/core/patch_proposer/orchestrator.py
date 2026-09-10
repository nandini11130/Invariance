"""Patch-proposer orchestrator: LLM-first with a deterministic grounded fallback."""
from typing import List, Optional, Tuple

from app.config import USE_LLM
from app.core.patch_proposer.rfc6902_builder import propose_deterministic


def propose_patch(order_id: str, payload: dict, nack_reason: str) -> Tuple[str, List[dict], Optional[str], float]:
    if USE_LLM:
        try:
            from app.core.patch_proposer.llm_client import propose_via_llm

            return propose_via_llm(order_id, payload, nack_reason)
        except Exception:
            # Never let a flaky LLM call break the demo; fall back to deterministic grounding.
            pass
    return propose_deterministic(order_id, payload, nack_reason)
