import { CheckCircle2, XCircle } from "lucide-react";
import type { DryRunResult } from "@/lib/api";

export default function PreflightResult({ result }: { result: DryRunResult | null }) {
  if (!result) return null;
  const passed = result.status === "PASS";
  return (
    <div
      className={`flex items-center gap-2 rounded-md border p-3 text-sm ${
        passed ? "border-green-700 bg-green-950/60 text-green-300" : "border-red-700 bg-red-950/60 text-red-300"
      }`}
    >
      {passed ? <CheckCircle2 size={16} /> : <XCircle size={16} />}
      Pre-flight Dry Run: {result.validation_code} {passed ? "OK — Schema Validated" : "FAILED"} — {result.message}
    </div>
  );
}
