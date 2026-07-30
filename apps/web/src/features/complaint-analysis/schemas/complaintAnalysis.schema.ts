import { z } from "zod";

export const categoriaSchema = z.enum([
  "Cobrança Indevida",
  "Fraude/Transação Não Reconhecida",
  "Atendimento",
  "Renegociação",
  "Falha Operacional",
  "Privacidade e Segurança",
  "Outros",
]);

export const produtoSchema = z.enum([
  "Cartão de Crédito",
  "Conta Corrente",
  "Pix",
  "Empréstimo/Financiamento",
  "Seguro",
  "Investimentos",
  "Outros",
]);

export const sentimentoSchema = z.enum([
  "Positivo",
  "Neutro",
  "Negativo",
  "Crítico",
]);

export const urgenciaSchema = z.enum(["Baixa", "Média", "Alta", "Crítica"]);

export const riskLevelSchema = z.enum([
  "Baixo",
  "Médio",
  "Alto",
  "Crítico",
]);

export const externalMentionSchema = z.enum([
  "Banco Central",
  "Procon",
  "Ação judicial",
]);

export const riskEvidenceSchema = z.object({
  politica_id: z.string().min(1),
  trecho_id: z.string().min(1),
  justificativa: z.string().min(1),
});

export const riskAnalysisSchema = z.object({
  fraude: riskLevelSchema,
  regulatorio: riskLevelSchema,
  financeiro: riskLevelSchema,
  reputacional: riskLevelSchema,
  privacidade: riskLevelSchema,
  fatores_detectados: z.array(z.string()),
  evidencias: z.array(riskEvidenceSchema),
  sinais_detectados: z.object({
    risco_juridico_explicito: z.boolean(),
    mencoes_externas: z.array(externalMentionSchema),
  }),
  nivel_geral: riskLevelSchema,
});

export const escalationReasonSchema = z.enum([
  "Risco de privacidade crítico",
  "Risco de fraude crítico",
  "Risco regulatório crítico",
  "Risco jurídico explícito",
  "Menção ao Banco Central",
  "Menção ao Procon",
  "Ação judicial mencionada",
  "Risco de privacidade alto",
  "Risco de fraude alto",
  "Risco regulatório alto",
  "Risco financeiro alto",
  "Risco reputacional alto",
  "Risco financeiro crítico",
  "Risco reputacional crítico",
  "Ausência de política aplicável",
]);

const escalationDestinationSchema = z.enum([
  "Prevenção a Fraudes",
  "Compliance",
  "Segurança da Informação",
  "Jurídico",
  "Ouvidoria",
  "Atendimento Especializado",
]);

const escalatedDecisionSchema = z.object({
  necessaria: z.literal(true),
  nivel: z.enum(["Imediata", "Prioritária", "Normal"]),
  destino: escalationDestinationSchema,
  motivos: z.array(escalationReasonSchema).min(1),
  regra_acionada: z.enum([
    "ESC-001",
    "ESC-002",
    "ESC-003",
    "ESC-004",
    "ESC-005",
    "ESC-006",
    "ESC-007",
  ]),
  revisao_humana: z.literal(true),
});

const noEscalationDecisionSchema = z.object({
  necessaria: z.literal(false),
  nivel: z.literal("Sem escalação"),
  destino: z.null(),
  motivos: z.array(escalationReasonSchema).length(0),
  regra_acionada: z.literal("ESC-008"),
  revisao_humana: z.literal(false),
});

export const escalationDecisionSchema = z.discriminatedUnion("necessaria", [
  escalatedDecisionSchema,
  noEscalationDecisionSchema,
]);

export const complaintAnalysisResponseSchema = z.object({
  analysis: z.object({
    categoria: categoriaSchema,
    produto: produtoSchema,
    sentimento: sentimentoSchema,
    urgencia: urgenciaSchema,
    resumo: z.string().min(1).max(300),
    risco: riskAnalysisSchema,
    escalacao: escalationDecisionSchema,
  }),
  metadata: z.object({
    request_id: z.string().min(1),
    provider: z.string().min(1),
    processed_at: z.string().datetime(),
  }),
});
