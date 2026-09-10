import { TrendingUp } from "lucide-react";

const AVG_MANUAL_HANDLING_MINUTES = 45;
const FULLY_LOADED_OPS_COST_PER_HOUR = 85;

export default function BusinessImpact({
  orderValue,
  totalOrders,
  totalValueProtected,
}: {
  orderValue: number;
  totalOrders: number;
  totalValueProtected: number;
}) {
  const laborCostAvoided = (AVG_MANUAL_HANDLING_MINUTES / 60) * FULLY_LOADED_OPS_COST_PER_HOUR;

  return (
    <div className="rounded-lg border border-emerald-800 bg-emerald-950/30 p-4">
      <div className="flex items-center gap-2 text-emerald-400">
        <TrendingUp size={16} />
        <h3 className="text-sm font-semibold">Business KPI Impact</h3>
      </div>
      <dl className="mt-2 grid grid-cols-2 gap-3 text-sm">
        <div>
          <dt className="text-xs text-gray-500">This order&apos;s value unblocked</dt>
          <dd className="font-mono text-emerald-300">${orderValue.toFixed(2)}</dd>
        </div>
        <div>
          <dt className="text-xs text-gray-500">Manual handling time avoided</dt>
          <dd className="font-mono text-emerald-300">~{AVG_MANUAL_HANDLING_MINUTES} min</dd>
        </div>
        <div>
          <dt className="text-xs text-gray-500">Session: orders remediated</dt>
          <dd className="font-mono text-emerald-300">{totalOrders}</dd>
        </div>
        <div>
          <dt className="text-xs text-gray-500">Session: total value protected</dt>
          <dd className="font-mono text-emerald-300">${totalValueProtected.toFixed(2)}</dd>
        </div>
      </dl>
      <p className="mt-2 text-[11px] text-gray-600">
        Illustrative estimate: {AVG_MANUAL_HANDLING_MINUTES}-min average manual NACK triage at a $
        {FULLY_LOADED_OPS_COST_PER_HOUR}/hr fully-loaded ops cost (≈${laborCostAvoided.toFixed(2)}/order).
      </p>
    </div>
  );
}
