import { analyzeComplaint } from "../src/features/complaint-analysis/api/analyzeComplaint";
import type { ComplaintAnalysisResponse } from "../src/features/complaint-analysis/types/complaintAnalysis.types";

const response: ComplaintAnalysisResponse = {
  analysis: {
    categoria: "Cobrança Indevida",
    produto: "Cartão de Crédito",
    sentimento: "Crítico",
    urgencia: "Alta",
    resumo: "Cliente relata cobrança não reconhecida.",
    risco: {
      fraude: "Alto",
      regulatorio: "Baixo",
      financeiro: "Médio",
      reputacional: "Baixo",
      privacidade: "Baixo",
      fatores_detectados: ["Transação não reconhecida"],
      evidencias: [],
      sinais_detectados: {
        risco_juridico_explicito: false,
        mencoes_externas: [],
      },
      nivel_geral: "Alto",
    },
    escalacao: {
      necessaria: true,
      nivel: "Prioritária",
      destino: "Prevenção a Fraudes",
      motivos: [
        "Risco de fraude alto",
        "Ausência de política aplicável",
      ],
      regra_acionada: "ESC-006",
      revisao_humana: true,
    },
  },
  metadata: {
    request_id: "request-123",
    provider: "mock",
    processed_at: "2026-07-30T12:00:00Z",
  },
};

describe("analyzeComplaint", () => {
  it("valida e preserva o contrato completo do Nível 2", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify(response), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    const result = await analyzeComplaint({
      texto: "Existe uma cobrança não reconhecida no meu cartão.",
    });

    expect(result).toEqual(response);
    expect(result.analysis.risco.nivel_geral).toBe("Alto");
    expect(result.analysis.escalacao.regra_acionada).toBe("ESC-006");
  });

  it("rejeita uma resposta antiga sem risco e escalação", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          analysis: {
            categoria: "Atendimento",
            produto: "Outros",
            sentimento: "Neutro",
            urgencia: "Baixa",
            resumo: "Cliente solicita informações.",
          },
          metadata: response.metadata,
        }),
        {
          status: 200,
          headers: { "Content-Type": "application/json" },
        },
      ),
    );

    await expect(
      analyzeComplaint({
        texto: "Preciso de informações adicionais sobre o atendimento.",
      }),
    ).rejects.toMatchObject({
      code: "invalid_api_response",
    });
  });

  it("rejeita valores livres nos campos de decisão", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          ...response,
          analysis: {
            ...response.analysis,
            escalacao: {
              ...response.analysis.escalacao,
              nivel: "Urgentíssima",
              destino: "Gerência",
            },
          },
        }),
        {
          status: 200,
          headers: { "Content-Type": "application/json" },
        },
      ),
    );

    await expect(
      analyzeComplaint({
        texto: "Existe uma cobrança não reconhecida no meu cartão.",
      }),
    ).rejects.toMatchObject({
      code: "invalid_api_response",
    });
  });
});
