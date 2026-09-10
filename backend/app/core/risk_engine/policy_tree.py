"""Deterministic tier thresholds. The LLM never decides whether to auto-replay."""
from app.models.risk_models import RiskTier

GREEN_MAX = 29
AMBER_MAX = 69


def tier_for_score(score: int) -> RiskTier:
    if score <= GREEN_MAX:
        return RiskTier.GREEN
    if score <= AMBER_MAX:
        return RiskTier.AMBER
    return RiskTier.RED


def requires_approval(tier: RiskTier) -> bool:
    return tier != RiskTier.GREEN
