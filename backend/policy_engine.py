"""Deterministic JSON-pointer risk scoring. The LLM proposes; this engine decides."""
import re
from typing import List

from schemas import JsonPatchOperation, PolicyEvaluationResult, RiskTier

PATH_RISK_MAP = [
    # Critical / Fiscal / State (Score 80-100)
    (r"^/lines/\d+/(unit_price|price|tax_amount)$", 95, "Direct mutation to order economics / fiscal fields."),
    (r"^/lines/\d+/(quantity|uom|sku)$", 80, "Alters physical inventory count or SKU identity."),
    (r"^/fulfillment_node_id$", 85, "Changes warehouse or dark store physical fulfillment route."),
    # Moderate / Operational (Score 30-50)
    (r"^/priority_tier$", 45, "Alters SLA processing schedule."),
    (r"^/shipping_address/country_code$", 50, "Changes international customs jurisdiction."),
    # Low / Structural / Formatting (Score 5-25)
    (r"^/shipping_address/(postal_code|zip)$", 15, "Postal code normalization."),
    (r"^/shipping_address/(address_line_1|address_line_2|city)$", 20, "Street address standardization."),
    (r"^/timestamps/.*$", 10, "ISO date-time normalization."),
]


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
            violations.append(f"[{op.path}] -> Unmapped JSON path; defaulting to high risk (+75)")
            max_risk = max(max_risk, 75)

    if max_risk < 30:
        tier = RiskTier.GREEN
        requires_approval = False
    elif max_risk < 70:
        tier = RiskTier.AMBER
        requires_approval = True
    else:
        tier = RiskTier.RED
        requires_approval = True

    return PolicyEvaluationResult(
        risk_score=max_risk,
        tier=tier,
        violating_paths=violations,
        requires_maker_checker=requires_approval,
        governance_rationale=(
            "Autonomous zero-touch approved."
            if not requires_approval
            else "Quarantined: high-risk operational or fiscal paths modified."
        ),
    )
