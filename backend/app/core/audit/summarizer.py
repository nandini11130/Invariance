"""AI-assisted justification summary for maker-checker quarantine.

The model only *drafts* a plain-English summary of the proposed patch and its risk for the
human approver to read/edit before signing — it never submits, approves, or writes to the
audit ledger itself. Falls back to a deterministic template when no LLM is configured.
"""
import logging
from typing import List, Optional

from app.config import USE_LLM
from app.models.patch_models import JsonPatchOperation
from app.models.risk_models import PolicyEvaluationResult

logger = logging.getLogger("invariant.audit.summarizer")


def _deterministic_summary(root_cause: str, patch: List[JsonPatchOperation], policy: PolicyEvaluationResult) -> str:
    paths = ", ".join(op.path for op in patch)
    return (
        f"Proposed patch modifies [{paths}]. Root cause: {root_cause} "
        f"Risk score {policy.risk_score}/100 ({policy.tier.value}) — {policy.governance_rationale} "
        f"Violating paths: {'; '.join(policy.violating_paths)}"
    )


def summarize_for_approval(
    root_cause: str, patch: List[JsonPatchOperation], policy: PolicyEvaluationResult
) -> Optional[str]:
    if USE_LLM:
        try:
            from openai import OpenAI

            client = OpenAI()
            paths = ", ".join(op.path for op in patch)
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Summarize this proposed order patch in one or two plain-English sentences for "
                            "a Fulfillment Director approving it in a maker-checker workflow. Mention the "
                            "business risk, not JSON syntax. Do not approve or recommend approval yourself."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"root_cause={root_cause}\npatched_paths={paths}\n"
                            f"risk={policy.risk_score} ({policy.tier.value})"
                        ),
                    },
                ],
            )
            return resp.choices[0].message.content.strip()
        except Exception:
            logger.exception("AI justification summary failed; using deterministic template.")
    return _deterministic_summary(root_cause, patch, policy)
