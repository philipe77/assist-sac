import { Badge } from "../../shared/components/Badge";
import { Card } from "../../shared/components/Card";

export function DashboardPage() {
  return (
    <div className="mx-auto max-w-3xl">
      <Card className="overflow-hidden">
        <div className="bg-[#0b2722] px-6 py-8 text-white sm:px-10">
          <Badge tone="warning">Em breve</Badge>
          <h1 className="mt-4 text-3xl font-extrabold tracking-tight">Dashboard</h1>
          <p className="mt-3 max-w-xl leading-7 text-emerald-50/70">
            Uma visão gerencial para acompanhar volume, categorias, produtos e
            prioridades das reclamações analisadas.
          </p>
        </div>
        <div className="grid gap-4 p-6 sm:grid-cols-3 sm:p-10">
          {["Volume por período", "Principais categorias", "Níveis de urgência"].map(
            (item) => (
              <div
                key={item}
                className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-5"
              >
                <div className="h-2 w-14 rounded-full bg-emerald-200" />
                <p className="mt-4 text-sm font-bold text-slate-700">{item}</p>
              </div>
            ),
          )}
        </div>
      </Card>
    </div>
  );
}

