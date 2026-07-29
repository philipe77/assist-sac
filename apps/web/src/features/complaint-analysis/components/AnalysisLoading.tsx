export function AnalysisLoading() {
  return (
    <div role="status" aria-live="polite" className="animate-pulse">
      <div className="flex items-center gap-3 border-b border-slate-100 px-6 py-5 sm:px-8">
        <div className="size-9 rounded-full bg-emerald-100" />
        <div>
          <div className="h-4 w-40 rounded bg-slate-200" />
          <div className="mt-2 h-3 w-64 max-w-full rounded bg-slate-100" />
        </div>
      </div>
      <div className="grid gap-4 p-6 sm:grid-cols-2 sm:p-8">
        {[1, 2, 3, 4].map((item) => (
          <div key={item} className="rounded-xl bg-slate-50 p-4">
            <div className="h-3 w-20 rounded bg-slate-200" />
            <div className="mt-3 h-5 w-36 rounded bg-slate-200" />
          </div>
        ))}
        <div className="rounded-xl bg-slate-50 p-4 sm:col-span-2">
          <div className="h-3 w-16 rounded bg-slate-200" />
          <div className="mt-3 h-4 w-full rounded bg-slate-200" />
          <div className="mt-2 h-4 w-3/4 rounded bg-slate-100" />
        </div>
      </div>
      <span className="sr-only">Analisando reclamação</span>
    </div>
  );
}

