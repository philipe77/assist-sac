import { ApiError } from "../../../shared/api/apiError";
import { httpClient } from "../../../shared/api/httpClient";
import { complaintAnalysisResponseSchema } from "../schemas/complaintAnalysis.schema";
import type {
  ComplaintAnalysisResponse,
  ComplaintInput,
} from "../types/complaintAnalysis.types";

export async function analyzeComplaint(
  input: ComplaintInput,
): Promise<ComplaintAnalysisResponse> {
  const response = await httpClient<unknown>("/complaints/analyze", {
    method: "POST",
    body: JSON.stringify(input),
  });

  const parsed = complaintAnalysisResponseSchema.safeParse(response);
  if (!parsed.success) {
    throw new ApiError(
      "A API retornou dados em um formato inesperado.",
      "invalid_api_response",
    );
  }
  return parsed.data;
}

