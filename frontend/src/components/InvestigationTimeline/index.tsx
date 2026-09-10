import { CheckCircle2, Circle, Loader2 } from "lucide-react";
import type { TimelineStep } from "@/lib/timeline";

export default function InvestigationTimeline({ steps }: { steps: TimelineStep[] }) {
  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900/40 p-4">
      <h3 className="text-xs uppercase tracking-wide text-gray-500 mb-3">Investigation Timeline</h3>
      <ol className="space-y-2">
        {steps.map((s, i) => (
          <li key={i} className="flex items-start gap-2 text-sm">
            {s.status === "done" && <CheckCircle2 size={16} className="mt-0.5 shrink-0 text-green-400" />}
            {s.status === "active" && <Loader2 size={16} className="mt-0.5 shrink-0 animate-spin text-sky-400" />}
            {s.status === "pending" && <Circle size={16} className="mt-0.5 shrink-0 text-gray-700" />}
            <div>
              <span className={s.status === "pending" ? "text-gray-600" : "text-gray-200"}>{s.label}</span>
              {s.detail && s.status !== "pending" && <p className="mt-0.5 text-xs text-gray-500">{s.detail}</p>}
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}
