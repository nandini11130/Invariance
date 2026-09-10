"""Combines path invariants + policy tree into a PolicyEvaluationResult."""
import re
from typing import List

from app.core.risk_engine.invariants import PATH_RISK_MAP, UNMAPPED_PATH_RISK
from app.core.risk_engine.policy_tree import requires_approval, tier_for_score
from app.models.patch_models import JsonPatchOperation
from app.models.risk_models import PolicyEvaluationResult


def evaluate_patch_risk(patch: List[JsonPatchOperation]) -> PolicyEvaluationResult:
    max_risk = 0
    violations = []

    for op in patch:
        path_matched = False
        for pattern, score, reason in PATH_RISK_MAP:
            if re.match(pattern, op.path):
                path_matched = True
                violations.append(f"[{op.path}] -> {reason} (+{score})")
                max_risk = max(max_risk, score)
                break

        if not path_matched:
            violations.append(f"[{op.path}] -> Unmapped JSON path; defaulting to high risk (+{UNMAPPED_PATH_RISK})")
            max_risk = max(max_risk, UNMAPPED_PATH_RISK)

    tier = tier_for_score(max_risk)
    approval_needed = requires_approval(tier)

    return PolicyEvaluationResult(
        risk_score=max_risk,
        tier=tier,
        violating_paths=violations,
        requires_maker_checker=approval_needed,
        governance_rationale=(
            "Autonomous zero-touch approved."
            if not approval_needed
            else "Quarantined: high-risk operational or fiscal paths modified."
        ),
    )
