import { Badge } from "../../shared/components/Badge";
import { Card } from "../../shared/components/Card";

export function BatchProcessingPage() {
  return (
    <div className="mx-auto max-w-3xl">
      <Card className="p-6 sm:p-10">
        <Badge tone="warning">Em breve</Badge>
        <div className="mt-6 grid gap-8 sm:grid-cols-[auto_1fr] sm:items-center">
          <span className="grid size-24 place-items-center rounded-3xl bg-emerald-50 text-emerald-700">
            <svg
              aria-hidden="true"
              className="size-11"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth="1.5"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 1 13.5 7.125v-1.5A3.375 3.375 0 0 0 10.125 2.25H8.25m0 12.75h7.5m-7.5 3h4.5M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.625a9.375 9.375 0 0 0-9.375-9.375Z"
              />
            </svg>
          </span>
          <div>
            <h1 className="text-3xl font-extrabold tracking-tight text-slate-950">
              Processamento em lote
            </h1>
            <p className="mt-3 leading-7 text-slate-600">
              Esta área será preparada para receber arquivos CSV, acompanhar o
              progresso de cada item e exportar as classificações estruturadas.
            </p>
          </div>
        </div>
      </Card>
    </div>
  );
}

