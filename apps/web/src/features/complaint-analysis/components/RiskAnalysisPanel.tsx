import { Badge } from "../../../shared/components/Badge";
import type {
  RiskAnalysis,
  RiskLevel,
} from "../types/complaintAnalysis.types";

interface RiskAnalysisPanelProps {
  risk: RiskAnalysis;
}

const riskTones = {
  Baixo: "success",
  Médio: "info",
  Alto: "warning",
  Crítico: "danger",
} as const satisfies Record<
  RiskLevel,
  "success" | "info" | "warning" | "danger"
>;

const dimensions = [
  { key: "fraude", label: "Fraude" },
  { key: "regulatorio", label: "Regulatório" },
  { key: "financeiro", label: "Financeiro" },
  { key: "reputacional", label: "Reputacional" },
  { key: "privacidade", label: "Privacidade" },
] as const;

export function RiskAnalysisPanel({ risk }: RiskAnalysisPanelProps) {
  const hasSignals =
    risk.sinais_detectados.risco_juridico_explicito ||
    risk.sinais_detectados.mencoes_externas.length > 0;

  return (
    <section
      aria-labelledby="risk-analysis-title"
      className="mt-4 rounded-xl border border-slate-200 bg-white p-5"
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.15em] text-slate-500">
            Avaliação do modelo
          </p>
          <h3
            id="risk-analysis-title"
            className="mt-1 font-extrabold text-slate-950"
          >
            Análise de risco
          </h3>
        </div>
        <Badge tone={riskTones[risk.nivel_geral]}>
          Risco geral: {risk.nivel_geral}
        </Badge>
      </div>

      <dl className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-3">
        {dimensions.map((dimension) => (
          <div
            key={dimension.key}
            className="rounded-lg bg-slate-50 px-3 py-2.5 ring-1 ring-inset ring-slate-100"
          >
            <dt className="text-[11px] font-semibold text-slate-500">
              {dimension.label}
            </dt>
            <dd className="mt-1">
              <Badge tone={riskTones[risk[dimension.key]]}>
                {risk[dimension.key]}
              </Badge>
            </dd>
          </div>
        ))}
      </dl>

      <div className="mt-4">
        <h4 className="text-xs font-bold text-slate-700">Fatores detectados</h4>
        {risk.fatores_detectados.length > 0 ? (
          <ul className="mt-2 flex flex-wrap gap-2">
            {risk.fatores_detectados.map((factor, index) => (
              <li
                key={`${index}:${factor}`}
                className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-600"
              >
                {factor}
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-1 text-xs text-slate-500">
            Nenhum fator adicional detectado.
          </p>
        )}
      </div>

      <div className="mt-4">
        <h4 className="text-xs font-bold text-slate-700">Sinais estruturados</h4>
        {hasSignals ? (
          <ul className="mt-2 space-y-1 text-xs text-slate-600">
            {risk.sinais_detectados.risco_juridico_explicito && (
              <li>Risco jurídico explícito</li>
            )}
            {risk.sinais_detectados.mencoes_externas.map((mention, index) => (
              <li key={`${index}:${mention}`}>Menção externa: {mention}</li>
            ))}
          </ul>
        ) : (
          <p className="mt-1 text-xs text-slate-500">
            Nenhum sinal jurídico ou externo detectado.
          </p>
        )}
      </div>

      <div className="mt-4">
        <h4 className="text-xs font-bold text-slate-700">
          Evidências de política
        </h4>
        {risk.evidencias.length > 0 ? (
          <ul className="mt-2 space-y-2">
            {risk.evidencias.map((evidence, index) => (
              <li
                key={`${index}:${evidence.politica_id}:${evidence.trecho_id}`}
                className="rounded-lg border border-slate-200 bg-slate-50 p-3"
              >
                <div className="flex flex-wrap gap-x-3 gap-y-1 font-mono text-[11px] text-slate-500">
                  <span>{evidence.politica_id}</span>
                  <span>{evidence.trecho_id}</span>
                </div>
                <p className="mt-2 text-xs leading-5 text-slate-700">
                  {evidence.justificativa}
                </p>
              </li>
            ))}
          </ul>
        ) : (
          <p
            role="status"
            className="mt-2 rounded-lg bg-amber-50 px-3 py-2 text-xs leading-5 text-amber-800 ring-1 ring-inset ring-amber-200"
          >
            Nenhuma política aplicável foi encontrada. O risco permanece
            inalterado e o caso exige revisão humana.
          </p>
        )}
      </div>
    </section>
  );
}
