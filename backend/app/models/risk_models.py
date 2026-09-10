"""Risk tiering and policy evaluation contracts."""
from enum import Enum
from typing import List

from pydantic import BaseModel, Field


class RiskTier(str, Enum):
    GREEN = "GREEN"
    AMBER = "AMBER"
    RED = "RED"


class PolicyEvaluationResult(BaseModel):
    risk_score: int = Field(..., ge=0, le=100)
    tier: RiskTier
    violating_paths: List[str]
    requires_maker_checker: bool
    governance_rationale: str
