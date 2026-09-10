"use client";

const STEPS = [
  "Ingest NACK",
  "Patch Proposer (Catalog-Grounded)",
  "Risk Engine",
  "Preflight Dry-Run",
  "Replay / Maker-Checker",
  "Audit Ledger",
];

export type PipelineStage = "idle" | "triaged" | "complete";

const ACTIVE_COUNT: Record<PipelineStage, number> = {
  idle: 0,
  triaged: 3,
  complete: 6,
};

export default function ArchitectureVisualizer({ stage }: { stage: PipelineStage }) {
  const activeCount = ACTIVE_COUNT[stage];
  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900/40 p-4">
      <h3 className="text-xs uppercase tracking-wide text-gray-500 mb-3">Pipeline</h3>
      <div className="flex flex-wrap items-center gap-2">
        {STEPS.map((step, i) => (
          <div key={step} className="flex items-center gap-2">
            <span
              className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                i < activeCount
                  ? "border-sky-500 bg-sky-950/60 text-sky-300"
                  : "border-gray-800 bg-gray-900 text-gray-600"
              }`}
            >
              {step}
            </span>
            {i < STEPS.length - 1 && <span className="text-gray-700">→</span>}
          </div>
        ))}
      </div>
    </div>
  );
}
