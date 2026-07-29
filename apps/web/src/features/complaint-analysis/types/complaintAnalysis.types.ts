export interface ComplaintInput {
  texto: string;
}

export interface ComplaintAnalysis {
  categoria: string;
  produto: string;
  sentimento: string;
  urgencia: string;
  resumo: string;
}

export interface AnalysisMetadata {
  request_id: string;
  provider: string;
  processed_at: string;
}

export interface ComplaintAnalysisResponse {
  analysis: ComplaintAnalysis;
  metadata: AnalysisMetadata;
}

