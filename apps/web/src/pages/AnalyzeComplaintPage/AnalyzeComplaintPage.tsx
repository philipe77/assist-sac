import { AnalysisLoading } from "../../features/complaint-analysis/components/AnalysisLoading";
import { AnalysisResult } from "../../features/complaint-analysis/components/AnalysisResult";
import { ComplaintForm } from "../../features/complaint-analysis/components/ComplaintForm";
import { useComplaintAnalysis } from "../../features/complaint-analysis/hooks/useComplaintAnalysis";
import { Card } from "../../shared/components/Card";
import { ErrorMessage } from "../../shared/components/ErrorMessage";

export function AnalyzeComplaintPage() {
  const { analyze, error, isLoading, result } = useComplaintAnalysis();

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1.08fr)_minmax(380px,0.92fr)]">
      <Card className="p-6 sm:p-8">
        <ComplaintForm isLoading={isLoading} onSubmit={analyze} />
      </Card>

      <div className="space-y-4 lg:sticky lg:top-6">
        {error && <ErrorMessage message={error} />}
        <Card className="min-h-80 overflow-hidden">
          {isLoading ? (
            <AnalysisLoading />
          ) : result ? (
            <AnalysisResult result={result} />
          ) : (
            <div className="grid min-h-80 place-items-center px-8 py-12 text-center">
              <div>
                <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-slate-100 text-slate-400">
                  <svg
                    aria-hidden="true"
                    className="size-7"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth="1.7"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M9 12.75 11.25 15 15 9.75M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z"
                    />
                  </svg>
                </span>
                <h2 className="mt-4 font-extrabold text-slate-800">
                  O resultado aparecerá aqui
                </h2>
                <p className="mx-auto mt-2 max-w-xs text-sm leading-6 text-slate-500">
                  Preencha o relato ao lado para receber uma classificação
                  estruturada e pronta para encaminhamento.
                </p>
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}

