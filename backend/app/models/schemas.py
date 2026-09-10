"""Pydantic v2 request/response contracts for the Invariant API."""
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.patch_models import JsonPatchOperation
from app.models.risk_models import PolicyEvaluationResult, RiskTier


class LLMPatchProposal(BaseModel):
    """Structured-output contract for the LLM/agent diagnostic step only.

    Deliberately excludes `policy` — risk tiering is never something the model decides;
    that stays with app.core.risk_engine (see docs/architecture.md).
    """

    root_cause_analysis: str
    proposed_patch: List[JsonPatchOperation]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    referenced_catalog_rule: Optional[str] = None


class NackTriageResponse(BaseModel):
    order_id: str
    root_cause_analysis: str
    proposed_patch: List[JsonPatchOperation]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    referenced_catalog_rule: Optional[str] = None
    policy: PolicyEvaluationResult
    original_payload: dict
    patched_preview: Optional[dict] = None
    suggested_justification: Optional[str] = None
    agent_trace: List[dict] = Field(default_factory=list)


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
