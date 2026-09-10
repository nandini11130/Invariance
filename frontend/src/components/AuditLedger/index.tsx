import { ShieldCheck, ShieldAlert } from "lucide-react";
import type { AuditRecord } from "@/lib/api";

export default function AuditLedger({ entries, chainValid }: { entries: AuditRecord[]; chainValid: boolean }) {
  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900/40 p-4">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold">SHA-256 Audit Ledger</h3>
        {chainValid ? (
          <span className="flex items-center gap-1 text-xs text-green-400">
            <ShieldCheck size={14} /> chain verified
          </span>
        ) : (
          <span className="flex items-center gap-1 text-xs text-red-400">
            <ShieldAlert size={14} /> chain tampered
          </span>
        )}
      </div>
      <div className="mt-3 space-y-2 max-h-64 overflow-y-auto">
        {entries.length === 0 && <p className="text-sm text-gray-500">No audit entries yet.</p>}
        {[...entries].reverse().map((e) => (
          <div key={e.seq} className="rounded-md border border-gray-800 p-2 text-xs font-mono">
            <div className="flex justify-between text-gray-400">
              <span>#{e.seq} · {e.order_id}</span>
              <span>{e.approver_role}</span>
            </div>
            <div className="text-gray-500 truncate">justification: {e.justification}</div>
            <div className="text-gray-600 truncate">hash: {e.entry_hash}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
