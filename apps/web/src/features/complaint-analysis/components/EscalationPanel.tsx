import { Badge } from "../../../shared/components/Badge";
import type { EscalationDecision } from "../types/complaintAnalysis.types";

interface EscalationPanelProps {
  decision: EscalationDecision;
}

const escalationTones = {
  Imediata: "danger",
  Prioritária: "warning",
  Normal: "info",
  "Sem escalação": "success",
} as const;

export function EscalationPanel({ decision }: EscalationPanelProps) {
  return (
    <section
      aria-labelledby="escalation-title"
      className="mt-4 rounded-xl border border-slate-200 bg-slate-50/70 p-5"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.15em] text-slate-500">
            Motor determinístico
          </p>
          <h3
            id="escalation-title"
            className="mt-1 font-extrabold text-slate-950"
          >
            Decisão de escalação
          </h3>
        </div>
        <Badge tone={escalationTones[decision.nivel]}>{decision.nivel}</Badge>
      </div>

      <dl className="mt-4 grid gap-3 sm:grid-cols-3">
        <div>
          <dt className="text-[11px] font-semibold text-slate-500">Destino</dt>
          <dd className="mt-1 text-sm font-bold text-slate-800">
            {decision.destino ?? "Não aplicável"}
          </dd>
        </div>
        <div>
          <dt className="text-[11px] font-semibold text-slate-500">
            Regra acionada
          </dt>
          <dd className="mt-1 font-mono text-sm font-bold text-slate-800">
            {decision.regra_acionada}
          </dd>
        </div>
        <div>
          <dt className="text-[11px] font-semibold text-slate-500">
            Revisão humana
          </dt>
          <dd className="mt-1 text-sm font-bold text-slate-800">
            {decision.revisao_humana ? "Obrigatória" : "Não necessária"}
          </dd>
        </div>
      </dl>

      <div className="mt-4 border-t border-slate-200 pt-4">
        <h4 className="text-xs font-bold text-slate-700">Motivos</h4>
        {decision.motivos.length > 0 ? (
          <ul className="mt-2 space-y-1.5 text-xs text-slate-600">
            {decision.motivos.map((reason, index) => (
              <li key={`${index}:${reason}`} className="flex gap-2">
                <span aria-hidden="true" className="text-emerald-600">
                  •
                </span>
                <span>{reason}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-1 text-xs text-slate-500">
            Nenhum motivo de escalação foi identificado.
          </p>
        )}
      </div>
    </section>
  );
}
