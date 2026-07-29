import { useState } from "react";

import { Button } from "../../../shared/components/Button";
import { copyToClipboard } from "../../../shared/utils/copyToClipboard";
import type { ComplaintAnalysisResponse } from "../types/complaintAnalysis.types";

interface JsonViewerProps {
  result: ComplaintAnalysisResponse;
}

export function JsonViewer({ result }: JsonViewerProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [copyStatus, setCopyStatus] = useState<"idle" | "copied" | "error">(
    "idle",
  );
  const json = JSON.stringify(result, null, 2);

  async function handleCopy() {
    try {
      await copyToClipboard(json);
      setCopyStatus("copied");
      window.setTimeout(() => setCopyStatus("idle"), 2_000);
    } catch {
      setCopyStatus("error");
    }
  }

  return (
    <div className="border-t border-slate-100 px-6 py-4 sm:px-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => setIsOpen((current) => !current)}
          aria-expanded={isOpen}
          className="inline-flex min-h-10 items-center gap-2 rounded-lg px-2 text-sm font-bold text-slate-600 transition hover:bg-slate-50 hover:text-slate-950 focus-visible:outline-2 focus-visible:outline-emerald-500"
        >
          <svg
            aria-hidden="true"
            className={`size-4 transition ${isOpen ? "rotate-90" : ""}`}
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth="2"
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="m9 5 7 7-7 7" />
          </svg>
          {isOpen ? "Ocultar JSON" : "Exibir JSON"}
        </button>

        <Button onClick={handleCopy} variant="secondary" className="min-h-10 py-2">
          <svg
            aria-hidden="true"
            className="size-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth="2"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M15.75 17.25v3.375c0 .62-.504 1.125-1.125 1.125h-9.75c-.621 0-1.125-.504-1.125-1.125V10.875c0-.621.504-1.125 1.125-1.125H8.25m7.5 7.5h3.375c.621 0 1.125-.504 1.125-1.125V6.108c0-.299-.119-.585-.33-.796l-3.982-3.982A1.125 1.125 0 0 0 15.142 1H10.875C10.254 1 9.75 1.504 9.75 2.125v14c0 .621.504 1.125 1.125 1.125h4.875Z"
            />
          </svg>
          {copyStatus === "copied"
            ? "JSON copiado!"
            : copyStatus === "error"
              ? "Não foi possível copiar"
              : "Copiar JSON"}
        </Button>
      </div>

      {isOpen && (
        <pre className="mt-4 max-h-96 overflow-auto rounded-xl bg-slate-950 p-5 text-xs leading-6 text-emerald-200 shadow-inner">
          <code>{json}</code>
        </pre>
      )}
    </div>
  );
}

