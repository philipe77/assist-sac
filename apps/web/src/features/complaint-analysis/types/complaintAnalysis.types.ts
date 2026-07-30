import type { z } from "zod";

import type {
  complaintAnalysisResponseSchema,
  escalationDecisionSchema,
  riskAnalysisSchema,
  riskLevelSchema,
} from "../schemas/complaintAnalysis.schema";

export interface ComplaintInput {
  texto: string;
}

export type RiskLevel = z.infer<typeof riskLevelSchema>;
export type RiskAnalysis = z.infer<typeof riskAnalysisSchema>;
export type EscalationDecision = z.infer<typeof escalationDecisionSchema>;
export type ComplaintAnalysisResponse = z.infer<
  typeof complaintAnalysisResponseSchema
>;
export type ComplaintAnalysis = ComplaintAnalysisResponse["analysis"];
export type AnalysisMetadata = ComplaintAnalysisResponse["metadata"];
