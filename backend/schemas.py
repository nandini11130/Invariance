"""Pydantic v2 data contracts for the Invariant governance tower."""
from enum import Enum
from typing import Any, List, Literal, Optional

from pydantic import BaseModel, Field


class PatchOp(str, Enum):
    ADD = "add"
    REMOVE = "remove"
    REPLACE = "replace"
    TEST = "test"
    MOVE = "move"
    COPY = "copy"


class JsonPatchOperation(BaseModel):
    model_config = {"populate_by_name": True}

    op: PatchOp
    path: str = Field(..., description="RFC 6901 JSON pointer path, e.g. /lines/0/uom")
    value: Optional[Any] = Field(None, description="Value to insert or replace")
    from_: Optional[str] = Field(None, alias="from", description="Source path for move/copy")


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


# --- Downstream WMS intake schema (mock Manhattan/Blue Yonder contract) ---


class WMSIntakeLine(BaseModel):
    sku: str
    uom: Literal["EA", "CS"]
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)


class WMSIntakeAddress(BaseModel):
    address_line_1: str
    city: str
    postal_code: str = Field(min_length=6, max_length=6)
    country_code: str


class WMSIntakeSchema(BaseModel):
    order_id: str
    fulfillment_node_id: str
    shipping_address: WMSIntakeAddress
    lines: List[WMSIntakeLine] = Field(min_length=1)

