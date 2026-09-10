"""Standalone risk-scoring endpoint: evaluate a patch without running full triage."""
from typing import List

from fastapi import APIRouter

from app.core.risk_engine.scorer import evaluate_patch_risk
from app.models.patch_models import JsonPatchOperation
from app.models.risk_models import PolicyEvaluationResult

router = APIRouter(prefix="/api/risk", tags=["risk"])


@router.post("/evaluate", response_model=PolicyEvaluationResult)
async def evaluate_risk(patch: List[JsonPatchOperation]):
    return evaluate_patch_risk(patch)
