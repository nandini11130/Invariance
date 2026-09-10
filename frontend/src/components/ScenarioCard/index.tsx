import type { Scenario } from "@/lib/api";
import RiskScoreBadge from "@/components/RiskScoreBadge";

export default function ScenarioCard({
  scenario,
  active,
  onSelect,
}: {
  scenario: Scenario;
  active: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      onClick={onSelect}
      className={`text-left rounded-xl border p-4 transition ${
        active ? "border-sky-500 bg-sky-950/40" : "border-gray-800 bg-gray-900/40 hover:border-gray-600"
      }`}
    >
      <div className="flex items-center justify-between gap-2">
        <h3 className="font-semibold">{scenario.title}</h3>
        <RiskScoreBadge tier={scenario.expected_tier} />
      </div>
      <p className="mt-2 text-sm text-gray-400">{scenario.description}</p>
      <p className="mt-3 font-mono text-xs text-gray-500">
        {scenario.order_id} · {scenario.nack_reason}
      </p>
    </button>
  );
}
