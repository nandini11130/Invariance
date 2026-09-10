"""Pydantic v2 request/response contracts for the Invariant API."""
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.patch_models import JsonPatchOperation
from app.models.risk_models import PolicyEvaluationResult, RiskTier


class NackTriageResponse(BaseModel):
    order_id: str
    root_cause_analysis: str
    proposed_patch: List[JsonPatchOperation]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    referenced_catalog_rule: Optional[str] = None
    policy: PolicyEvaluationResult
    original_payload: dict
    patched_preview: Optional[dict] = None


class TriageRequest(BaseModel):
    order_id: str
    original_payload: dict
    nack_reason: str
    downstream_target: str = "Manhattan_WMS_v2"
    node_id: Optional[str] = None
    revision_id: Optional[str] = None


class DryRunRequest(BaseModel):
    order_id: str
    original_payload: dict
    patch: List[JsonPatchOperation]


class DryRunResult(BaseModel):
    status: str
    validation_code: int
    patched_payload: Optional[dict] = None
    message: str


class AutoReplayRequest(BaseModel):
    order_id: str
    original_payload: dict
    patch: List[JsonPatchOperation]
    node_id: Optional[str] = None
    revision_id: Optional[str] = None


class ApprovalRequest(BaseModel):
    order_id: str
    original_payload: dict
    patch: List[JsonPatchOperation]
    approver_role: str
    approver_id: str
    justification: str
    node_id: Optional[str] = None
    revision_id: Optional[str] = None


class IdempotencyCheckRequest(BaseModel):
    order_id: str
    node_id: str
    revision_id: str


class IdempotencyResult(BaseModel):
    conflict: bool
    message: str
    fingerprint: str


class AuditRecord(BaseModel):
    seq: int
    order_id: str
    approver_id: str
    approver_role: str
    justification: str
    patch_applied: List[dict]
    prev_hash: str
    entry_hash: str
    timestamp: str


class Scenario(BaseModel):
    id: str
    title: str
    description: str
    order_id: str
    nack_reason: str
    original_payload: dict
    expected_tier: RiskTier
