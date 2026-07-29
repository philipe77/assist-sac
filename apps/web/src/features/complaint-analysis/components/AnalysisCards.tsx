import type { ComplaintAnalysis } from "../types/complaintAnalysis.types";

interface AnalysisCardsProps {
  analysis: ComplaintAnalysis;
}

const cardDetails = [
  {
    key: "categoria" as const,
    label: "Categoria",
    eyebrow: "Classificação",
    className: "from-sky-50 to-white text-sky-950 ring-sky-100",
  },
  {
    key: "produto" as const,
    label: "Produto",
    eyebrow: "Contexto",
    className: "from-violet-50 to-white text-violet-950 ring-violet-100",
  },
  {
    key: "sentimento" as const,
    label: "Sentimento",
    eyebrow: "Tom do cliente",
    className: "from-amber-50 to-white text-amber-950 ring-amber-100",
  },
  {
    key: "urgencia" as const,
    label: "Urgência",
    eyebrow: "Prioridade sugerida",
    className: "from-rose-50 to-white text-rose-950 ring-rose-100",
  },
];

export function AnalysisCards({ analysis }: AnalysisCardsProps) {
  return (
    <dl className="grid gap-3 sm:grid-cols-2">
      {cardDetails.map((card) => (
        <div
          key={card.key}
          className={`rounded-xl bg-gradient-to-br p-4 ring-1 ring-inset ${card.className}`}
        >
          <dt className="text-[11px] font-bold uppercase tracking-[0.15em] opacity-55">
            {card.eyebrow}
          </dt>
          <dd className="mt-2">
            <span className="block text-xs font-semibold opacity-65">{card.label}</span>
            <span className="mt-0.5 block text-base font-extrabold">
              {analysis[card.key]}
            </span>
          </dd>
        </div>
      ))}
    </dl>
  );
}

