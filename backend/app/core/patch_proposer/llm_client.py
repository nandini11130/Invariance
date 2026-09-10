"""Wraps the `instructor` + OpenAI structured-output call for patch proposals.

Single-shot fallback (no tool calls) used if the bounded diagnostic agent
(app.core.patch_proposer.agent) fails. Prefer the agent for real grounding.
"""
from typing import List, Optional, Tuple

from app.core.patch_proposer.prompt_templates import SYSTEM_PROMPT, build_user_prompt


def propose_via_llm(order_id: str, payload: dict, nack_reason: str) -> Tuple[str, List[dict], Optional[str], float]:
    import instructor
    from openai import OpenAI

    from app.models.schemas import LLMPatchProposal

    client = instructor.from_openai(OpenAI())
    result = client.chat.completions.create(
        model="gpt-4o-mini",
        response_model=LLMPatchProposal,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(order_id, nack_reason, payload)},
        ],
    )
    patch_ops = [op.model_dump(by_alias=True, exclude_none=True) for op in result.proposed_patch]
    return result.root_cause_analysis, patch_ops, result.referenced_catalog_rule, result.confidence_score
