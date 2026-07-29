import { useCallback, useState } from "react";

import { toApiError } from "../../../shared/api/apiError";
import { analyzeComplaint } from "../api/analyzeComplaint";
import type { ComplaintAnalysisResponse } from "../types/complaintAnalysis.types";

type AnalysisStatus = "idle" | "loading" | "success" | "error";

export function useComplaintAnalysis() {
  const [status, setStatus] = useState<AnalysisStatus>("idle");
  const [result, setResult] = useState<ComplaintAnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const analyze = useCallback(async (texto: string) => {
    setStatus("loading");
    setError(null);

    try {
      const response = await analyzeComplaint({ texto });
      setResult(response);
      setStatus("success");
    } catch (cause) {
      setResult(null);
      setError(toApiError(cause).message);
      setStatus("error");
    }
  }, []);

  return {
    analyze,
    error,
    isLoading: status === "loading",
    result,
    status,
  };
}

