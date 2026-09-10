"use client";

import { useState } from "react";
import { Lock, ShieldCheck, Sparkles } from "lucide-react";

export default function MakerCheckerPanel({
  orderId,
  onSubmit,
  onClose,
  submitting,
  suggestedJustification,
}: {
  orderId: string;
  onSubmit: (role: string, approverId: string, justification: string) => void;
  onClose: () => void;
  submitting: boolean;
  suggestedJustification?: string | null;
}) {
  const [role, setRole] = useState("FulfillmentDirector");
  const [approverId, setApproverId] = useState("");
  const [justification, setJustification] = useState(suggestedJustification || "");

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50">
      <div className="w-full max-w-md rounded-xl border border-amber-700 bg-gray-950 p-6">
        <div className="flex items-center gap-2 text-amber-400">
          <Lock size={18} />
          <h3 className="font-semibold">Dual-Key Maker-Checker Sign-Off</h3>
        </div>
        <p className="mt-2 text-sm text-gray-400">
          Order <span className="font-mono">{orderId}</span> requires an authorized approver to sign
          before this patch can be replayed downstream.
        </p>

        <label className="mt-4 block text-xs text-gray-400">Approver role</label>
        <select
          className="mt-1 w-full rounded-md bg-gray-900 border border-gray-700 p-2 text-sm"
          value={role}
          onChange={(e) => setRole(e.target.value)}
        >
          <option value="FulfillmentDirector">Fulfillment Director</option>
          <option value="IntegrationManager">Integration Manager</option>
        </select>

        <label className="mt-3 block text-xs text-gray-400">Approver ID</label>
        <input
          className="mt-1 w-full rounded-md bg-gray-900 border border-gray-700 p-2 text-sm"
          value={approverId}
          onChange={(e) => setApproverId(e.target.value)}
          placeholder="e.g. jdoe"
        />

        <label className="mt-3 block text-xs text-gray-400">Audit justification</label>
        {suggestedJustification && (
          <p className="mt-1 flex items-center gap-1 text-xs text-sky-400">
            <Sparkles size={12} /> AI-drafted summary prefilled below — review and edit before signing.
          </p>
        )}
        <textarea
          className="mt-1 w-full rounded-md bg-gray-900 border border-gray-700 p-2 text-sm"
          rows={3}
          value={justification}
          onChange={(e) => setJustification(e.target.value)}
          placeholder="Why is this patch safe to replay?"
        />

        <div className="mt-4 flex justify-end gap-2">
          <button onClick={onClose} className="rounded-md px-3 py-2 text-sm text-gray-400 hover:text-gray-200">
            Cancel
          </button>
          <button
            disabled={!approverId || !justification || submitting}
            onClick={() => onSubmit(role, approverId, justification)}
            className="flex items-center gap-2 rounded-md bg-amber-600 disabled:opacity-40 px-3 py-2 text-sm font-semibold text-black"
          >
            <ShieldCheck size={16} />
            {submitting ? "Signing…" : "Sign & Replay"}
          </button>
        </div>
      </div>
    </div>
  );
}
