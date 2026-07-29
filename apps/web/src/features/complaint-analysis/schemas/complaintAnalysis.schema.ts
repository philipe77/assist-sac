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

export const complaintAnalysisResponseSchema = z.object({
  analysis: z.object({
    categoria: categoriaSchema,
    produto: produtoSchema,
    sentimento: sentimentoSchema,
    urgencia: urgenciaSchema,
    resumo: z.string().min(1).max(300),
  }),
  metadata: z.object({
    request_id: z.string().min(1),
    provider: z.string().min(1),
    processed_at: z.string().datetime(),
  }),
});

