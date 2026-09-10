export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000";

export type PatchOp = "add" | "remove" | "replace" | "test" | "move" | "copy";

export interface JsonPatchOperation {
  op: PatchOp;
  path: string;
  value?: unknown;
  from?: string;
}

export type RiskTier = "GREEN" | "AMBER" | "RED";

export interface PolicyEvaluationResult {
  risk_score: number;
  tier: RiskTier;
  violating_paths: string[];
  requires_maker_checker: boolean;
  governance_rationale: string;
}

export interface Scenario {
  id: string;
  title: string;
  description: string;
  order_id: string;
  nack_reason: string;
  original_payload: Record<string, unknown>;
  expected_tier: RiskTier;
}

export interface AgentToolCall {
  tool: string;
  args: Record<string, unknown>;
  result: Record<string, unknown>;
}

export interface NackTriageResponse {
  order_id: string;
  root_cause_analysis: string;
  proposed_patch: JsonPatchOperation[];
  confidence_score: number;
  referenced_catalog_rule?: string | null;
  policy: PolicyEvaluationResult;
  original_payload: Record<string, unknown>;
  patched_preview?: Record<string, unknown> | null;
  suggested_justification?: string | null;
  agent_trace: AgentToolCall[];
}

export interface DryRunResult {
  status: string;
  validation_code: number;
  patched_payload?: Record<string, unknown> | null;
  message: string;
}

export interface AuditRecord {
  seq: number;
  order_id: string;
  approver_id: string;
  approver_role: string;
  justification: string;
  patch_applied: Record<string, unknown>[];
  prev_hash: string;
  entry_hash: string;
  timestamp: string;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options?.headers || {}) },
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      // ignore body parse failure
    }
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  scenarios: () => request<Scenario[]>("/api/scenarios"),

  triage: (payload: { order_id: string; original_payload: unknown; nack_reason: string; downstream_target?: string }) =>
    request<NackTriageResponse>("/api/triage", { method: "POST", body: JSON.stringify(payload) }),

  dryRun: (payload: { order_id: string; original_payload: unknown; patch: JsonPatchOperation[] }) =>
    request<DryRunResult>("/api/dry-run", { method: "POST", body: JSON.stringify(payload) }),

  autoReplay: (payload: {
    order_id: string;
    original_payload: unknown;
    patch: JsonPatchOperation[];
    node_id?: string;
    revision_id?: string;
  }) =>
    request<{ status: string; dry_run: DryRunResult; audit_entry: AuditRecord }>("/api/auto-replay", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  approveAndReprocess: (payload: {
    order_id: string;
    original_payload: unknown;
    patch: JsonPatchOperation[];
    approver_role: string;
    approver_id: string;
    justification: string;
    node_id?: string;
    revision_id?: string;
  }) =>
    request<{ status: string; dry_run: DryRunResult; audit_entry: AuditRecord }>("/api/approve-and-reprocess", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  idempotencyCheck: (payload: { order_id: string; node_id: string; revision_id: string }) =>
    request<{ conflict: boolean; message: string; fingerprint: string }>("/api/idempotency-check", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  auditLog: () => request<{ chain_valid: boolean; entries: AuditRecord[] }>("/api/audit-log"),
};
