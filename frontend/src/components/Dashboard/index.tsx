"use client";

import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { PlayCircle, Zap, ShieldAlert } from "lucide-react";
import { api, AuditRecord, DryRunResult, NackTriageResponse, Scenario } from "@/lib/api";
import { buildTimelineSteps, computeOrderValue } from "@/lib/timeline";
import ScenarioCard from "@/components/ScenarioCard";
import RiskScoreBadge from "@/components/RiskScoreBadge";
import PatchDiffViewer from "@/components/PatchDiffViewer";
import AuditLedger from "@/components/AuditLedger";
import MakerCheckerPanel from "@/components/MakerCheckerPanel";
import PreflightResult from "@/components/PreflightResult";
import InvestigationTimeline from "@/components/InvestigationTimeline";
import BusinessImpact from "@/components/BusinessImpact";
import ArchitectureVisualizer, { PipelineStage } from "@/components/ArchitectureVisualizer";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), { ssr: false });

export default function Dashboard({ initialScenarioId }: { initialScenarioId?: string }) {
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [selected, setSelected] = useState<Scenario | null>(null);
  const [triage, setTriage] = useState<NackTriageResponse | null>(null);
  const [triaging, setTriaging] = useState(false);
  const [dryRunResult, setDryRunResult] = useState<DryRunResult | null>(null);
  const [stage, setStage] = useState<PipelineStage>("idle");
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [auditEntries, setAuditEntries] = useState<AuditRecord[]>([]);
  const [chainValid, setChainValid] = useState(true);
  const [kpiTotals, setKpiTotals] = useState({ orders: 0, valueProtected: 0 });

  useEffect(() => {
    api
      .scenarios()
      .then((list) => {
        setScenarios(list);
        if (initialScenarioId) {
          const preset = list.find((s) => s.id === initialScenarioId);
          if (preset) handleSelect(preset);
        }
      })
      .catch((e) => setError(String(e)));
    refreshAudit();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialScenarioId]);

  function refreshAudit() {
    api
      .auditLog()
      .then((r) => {
        setAuditEntries(r.entries);
        setChainValid(r.chain_valid);
      })
      .catch(() => undefined);
  }

  async function handleSelect(scenario: Scenario) {
    setSelected(scenario);
    setTriage(null);
    setDryRunResult(null);
    setStage("idle");
    setStatus(null);
    setError(null);
    setBusy(true);
    setTriaging(true);
    try {
      const result = await api.triage({
        order_id: scenario.order_id,
        original_payload: scenario.original_payload,
        nack_reason: scenario.nack_reason,
      });
      setTriage(result);
      setStage("triaged");
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
      setTriaging(false);
    }
  }

  async function handleAutoReplay() {
    if (!triage) return;
    setBusy(true);
    setError(null);
    setStatus(null);
    try {
      const result = await api.autoReplay({
        order_id: triage.order_id,
        original_payload: triage.original_payload,
        patch: triage.proposed_patch,
        node_id: (triage.original_payload as { fulfillment_node_id?: string }).fulfillment_node_id,
        revision_id: "1",
      });
      setDryRunResult(result.dry_run);
      setStage("complete");
      setStatus(`Zero-touch auto-replay succeeded: ${result.dry_run.message}`);
      setKpiTotals((prev) => ({
        orders: prev.orders + 1,
        valueProtected: prev.valueProtected + computeOrderValue(triage.original_payload),
      }));
      refreshAudit();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function handleApprove(role: string, approverId: string, justification: string) {
    if (!triage) return;
    setBusy(true);
    setError(null);
    try {
      const result = await api.approveAndReprocess({
        order_id: triage.order_id,
        original_payload: triage.original_payload,
        patch: triage.proposed_patch,
        approver_role: role,
        approver_id: approverId,
        justification,
        node_id: (triage.original_payload as { fulfillment_node_id?: string }).fulfillment_node_id,
        revision_id: "1",
      });
      setDryRunResult(result.dry_run);
      setStage("complete");
      setStatus(`Maker-checker approved and replayed: ${result.dry_run.message}`);
      setShowModal(false);
      setKpiTotals((prev) => ({
        orders: prev.orders + 1,
        valueProtected: prev.valueProtected + computeOrderValue(triage.original_payload),
      }));
      refreshAudit();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen p-8 max-w-6xl mx-auto">
      <header>
        <h1 className="text-3xl font-bold">Invariant</h1>
        <p className="text-gray-400">Zero-trust OMS ↔ WMS governance &amp; remediation control tower.</p>
      </header>

      <section className="mt-6">
        <ArchitectureVisualizer stage={stage} />
      </section>

      <section className="mt-8">
        <h2 className="text-sm uppercase tracking-wide text-gray-500 mb-3">Trigger a NACK scenario</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {scenarios.map((s) => (
            <ScenarioCard key={s.id} scenario={s} active={selected?.id === s.id} onSelect={() => handleSelect(s)} />
          ))}
        </div>
      </section>

      {error && (
        <div className="mt-6 flex items-center gap-2 rounded-md border border-red-700 bg-red-950/60 p-3 text-sm text-red-300">
          <ShieldAlert size={16} /> {error}
        </div>
      )}
      {status && (
        <div className="mt-6 rounded-md border border-green-700 bg-green-950/60 p-3 text-sm text-green-300">
          {status}
        </div>
      )}
      {dryRunResult && (
        <div className="mt-4">
          <PreflightResult result={dryRunResult} />
        </div>
      )}

      {triage && (
        <section className="mt-8 grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="space-y-4">
            <div className="rounded-lg border border-gray-800 bg-gray-900/40 p-4">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold">Root Cause Analysis</h3>
                <RiskScoreBadge tier={triage.policy.tier} score={triage.policy.risk_score} />
              </div>
              <p className="mt-2 text-sm text-gray-300">{triage.root_cause_analysis}</p>
              {triage.referenced_catalog_rule && (
                <p className="mt-2 text-xs text-sky-400 font-mono">{triage.referenced_catalog_rule}</p>
              )}
              <p className="mt-2 text-xs text-gray-500">confidence: {(triage.confidence_score * 100).toFixed(0)}%</p>
              <ul className="mt-2 text-xs text-gray-500 list-disc list-inside">
                {triage.policy.violating_paths.map((v) => (
                  <li key={v}>{v}</li>
                ))}
              </ul>
              {triage.agent_trace.length > 0 && (
                <div className="mt-3 rounded-md border border-gray-800 bg-black/30 p-2">
                  <p className="text-xs uppercase tracking-wide text-gray-500">Diagnostic agent tool calls</p>
                  <ul className="mt-1 space-y-1 text-xs font-mono text-gray-400">
                    {triage.agent_trace.map((call, i) => (
                      <li key={i}>
                        {call.tool}({JSON.stringify(call.args)})
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            <div className="rounded-lg border border-gray-800 bg-gray-900/40 p-2">
              <h3 className="px-2 pt-2 font-semibold text-sm">RFC 6902 Proposed Patch</h3>
              <MonacoEditor
                height="180px"
                language="json"
                theme="vs-dark"
                value={JSON.stringify(triage.proposed_patch, null, 2)}
                options={{ readOnly: true, minimap: { enabled: false }, fontSize: 12 }}
              />
            </div>

            <div className="flex gap-3">
              {!triage.policy.requires_maker_checker ? (
                <button
                  disabled={busy}
                  onClick={handleAutoReplay}
                  className="flex items-center gap-2 rounded-md bg-green-600 disabled:opacity-40 px-4 py-2 text-sm font-semibold text-black"
                >
                  <Zap size={16} /> Zero-Touch Auto-Replay
                </button>
              ) : (
                <button
                  disabled={busy}
                  onClick={() => setShowModal(true)}
                  className="flex items-center gap-2 rounded-md bg-amber-600 disabled:opacity-40 px-4 py-2 text-sm font-semibold text-black"
                >
                  <PlayCircle size={16} /> Request Maker-Checker Approval
                </button>
              )}
            </div>
          </div>

          <div className="space-y-4">
            <PatchDiffViewer original={triage.original_payload} patched={triage.patched_preview} />
            <InvestigationTimeline
              steps={buildTimelineSteps({
                selected: !!selected,
                triaging,
                triage,
                dryRunResult,
                replayed: stage === "complete",
              })}
            />
            {stage === "complete" && (
              <BusinessImpact
                orderValue={computeOrderValue(triage.original_payload)}
                totalOrders={kpiTotals.orders}
                totalValueProtected={kpiTotals.valueProtected}
              />
            )}
            <AuditLedger entries={auditEntries} chainValid={chainValid} />
          </div>
        </section>
      )}

      {showModal && triage && (
        <MakerCheckerPanel
          orderId={triage.order_id}
          submitting={busy}
          onSubmit={handleApprove}
          onClose={() => setShowModal(false)}
          suggestedJustification={triage.suggested_justification}
        />
      )}
    </main>
  );
}
