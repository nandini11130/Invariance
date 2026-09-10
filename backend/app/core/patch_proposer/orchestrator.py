"""Patch-proposer orchestrator: bounded agent -> single-shot LLM -> deterministic fallback.

Each stage returns (root_cause, patch_ops, rule_cited, confidence, agent_trace); only the
agent stage populates agent_trace (the tool calls it made). Whichever stage succeeds, the
resulting patch still passes through app.core.risk_engine before it can be replayed —
no stage here ever decides risk or triggers a mutation.
"""
import logging
from typing import List, Optional, Tuple

from app.config import USE_LLM
from app.core.patch_proposer.rfc6902_builder import propose_deterministic

logger = logging.getLogger("invariant.patch_proposer")


def propose_patch(
    order_id: str, payload: dict, nack_reason: str
) -> Tuple[str, List[dict], Optional[str], float, List[dict]]:
    if USE_LLM:
        try:
            from app.core.patch_proposer.agent import propose_via_agent

            return propose_via_agent(order_id, payload, nack_reason)
        except Exception:
            logger.exception("Diagnostic agent failed for order %s; trying single-shot LLM.", order_id)

        try:
            from app.core.patch_proposer.llm_client import propose_via_llm

            root_cause, patch_ops, rule_cited, confidence = propose_via_llm(order_id, payload, nack_reason)
            return root_cause, patch_ops, rule_cited, confidence, []
        except Exception:
            logger.exception("Single-shot LLM fallback failed for order %s; using deterministic grounding.", order_id)

    root_cause, patch_ops, rule_cited, confidence = propose_deterministic(order_id, payload, nack_reason)
    return root_cause, patch_ops, rule_cited, confidence, []
