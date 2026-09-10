import type { DryRunResult, NackTriageResponse } from "@/lib/api";

export type StepStatus = "pending" | "active" | "done";

export interface TimelineStep {
  label: string;
  status: StepStatus;
  detail?: string;
}

export function buildTimelineSteps(params: {
  selected: boolean;
  triaging: boolean;
  triage: NackTriageResponse | null;
  dryRunResult: DryRunResult | null;
  replayed: boolean;
}): TimelineStep[] {
  const { selected, triaging, triage, dryRunResult, replayed } = params;

  const step = (done: boolean, active: boolean, label: string, detail?: string): TimelineStep => ({
    label,
    status: done ? "done" : active ? "active" : "pending",
    detail,
  });

  const requiresApproval = triage?.policy.requires_maker_checker ?? false;

  return [
    step(selected, false, "Order fails", selected ? "NACK received from downstream WMS" : undefined),
    step(!!triage, triaging, "AI investigates root cause", triage?.root_cause_analysis),
    step(!!triage?.referenced_catalog_rule, false, "AI cites grounding knowledge", triage?.referenced_catalog_rule ?? undefined),
    step((triage?.proposed_patch?.length ?? 0) > 0, false, "AI proposes remediation (RFC 6902)"),
    step(!!triage, false, "Risk engine independently scores", triage ? `${triage.policy.tier} · ${triage.policy.risk_score}/100` : undefined),
    step(
      !!triage,
      false,
      requiresApproval ? "Quarantined for maker-checker" : "Auto-approved (GREEN, zero-touch)"
    ),
    step(dryRunResult?.status === "PASS", false, "Replay succeeds", dryRunResult?.message),
    step(replayed, false, "Audit chain updated"),
    step(replayed, false, "Business KPI impact displayed"),
  ];
}

export function computeOrderValue(payload: Record<string, unknown>): number {
  const lines = (payload.lines as Array<{ quantity?: number; unit_price?: number }>) || [];
  return lines.reduce((sum, l) => sum + (l.quantity || 0) * (l.unit_price || 0), 0);
}
