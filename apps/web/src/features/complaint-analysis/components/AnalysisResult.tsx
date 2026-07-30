import { Badge } from "../../../shared/components/Badge";
import type { ComplaintAnalysisResponse } from "../types/complaintAnalysis.types";
import { AnalysisCards } from "./AnalysisCards";
import { EscalationPanel } from "./EscalationPanel";
import { JsonViewer } from "./JsonViewer";
import { RiskAnalysisPanel } from "./RiskAnalysisPanel";

interface AnalysisResultProps {
  result: ComplaintAnalysisResponse;
}

export function AnalysisResult({ result }: AnalysisResultProps) {
  const processedAt = new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(new Date(result.metadata.processed_at));

  return (
    <div aria-live="polite">
      <div className="flex flex-col gap-4 border-b border-slate-100 px-6 py-5 sm:flex-row sm:items-center sm:justify-between sm:px-8">
        <div className="flex items-center gap-3">
          <span className="grid size-10 shrink-0 place-items-center rounded-full bg-emerald-100 text-emerald-700">
            <svg
              aria-hidden="true"
              className="size-5"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth="2.5"
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="m5 12 4 4L19 6" />
            </svg>
          </span>
          <div>
            <h2 className="font-extrabold text-slate-950">Análise concluída</h2>
            <p className="mt-0.5 text-sm text-slate-500">
              A reclamação foi avaliada e está pronta para encaminhamento.
            </p>
          </div>
        </div>
        <Badge tone="success">Processado por {result.metadata.provider}</Badge>
      </div>

      <div className="p-6 sm:p-8">
        <AnalysisCards analysis={result.analysis} />
        <div className="mt-4 rounded-xl border border-slate-200 bg-slate-50/70 p-5">
          <p className="text-[11px] font-bold uppercase tracking-[0.15em] text-slate-500">
            Resumo
          </p>
          <p className="mt-2 text-sm leading-6 text-slate-700">
            {result.analysis.resumo}
          </p>
        </div>
        <RiskAnalysisPanel risk={result.analysis.risco} />
        <EscalationPanel decision={result.analysis.escalacao} />
        <div className="mt-4 flex flex-wrap gap-x-5 gap-y-1 text-[11px] text-slate-400">
          <span>Processado em {processedAt}</span>
          <span title={result.metadata.request_id}>
            ID: {result.metadata.request_id.slice(0, 8)}
          </span>
        </div>
      </div>

      <JsonViewer result={result} />
    </div>
  );
}
