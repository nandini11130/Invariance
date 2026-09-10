import type { RiskTier } from "@/lib/api";

const STYLES: Record<RiskTier, string> = {
  GREEN: "bg-green-950 text-green-400 border-green-700",
  AMBER: "bg-amber-950 text-amber-400 border-amber-700",
  RED: "bg-red-950 text-red-400 border-red-700",
};

export default function RiskScoreBadge({ tier, score }: { tier: RiskTier; score?: number }) {
  return (
    <span className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-sm font-semibold ${STYLES[tier]}`}>
      <span className="h-2 w-2 rounded-full bg-current" />
      {tier}
      {typeof score === "number" && <span className="opacity-70">· {score}/100</span>}
    </span>
  );
}
