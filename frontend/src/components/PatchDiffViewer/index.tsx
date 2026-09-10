"use client";

import dynamic from "next/dynamic";

const ReactDiffViewer = dynamic(() => import("react-diff-viewer-continued"), { ssr: false });

export default function PatchDiffViewer({
  original,
  patched,
}: {
  original: Record<string, unknown>;
  patched?: Record<string, unknown> | null;
}) {
  return (
    <div className="rounded-lg border border-gray-800 overflow-hidden text-xs">
      <ReactDiffViewer
        oldValue={JSON.stringify(original, null, 2)}
        newValue={JSON.stringify(patched ?? original, null, 2)}
        splitView
        useDarkTheme
        leftTitle="Original (poison) payload"
        rightTitle="Patched preview"
      />
    </div>
  );
}
