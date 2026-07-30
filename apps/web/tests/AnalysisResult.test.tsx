import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { AnalysisResult } from "../src/features/complaint-analysis/components/AnalysisResult";
import type { ComplaintAnalysisResponse } from "../src/features/complaint-analysis/types/complaintAnalysis.types";

const result: ComplaintAnalysisResponse = {
  analysis: {
    categoria: "Cobrança Indevida",
    produto: "Cartão de Crédito",
    sentimento: "Crítico",
    urgencia: "Alta",
    resumo: "Cliente relata cobrança não reconhecida.",
    risco: {
      fraude: "Alto",
      regulatorio: "Crítico",
      financeiro: "Alto",
      reputacional: "Baixo",
      privacidade: "Baixo",
      fatores_detectados: [
        "Transação não reconhecida",
        "Menção a órgão regulador",
      ],
      evidencias: [],
      sinais_detectados: {
        risco_juridico_explicito: false,
        mencoes_externas: ["Banco Central"],
      },
      nivel_geral: "Crítico",
    },
    escalacao: {
      necessaria: true,
      nivel: "Imediata",
      destino: "Compliance",
      motivos: [
        "Risco regulatório crítico",
        "Menção ao Banco Central",
        "Risco de fraude alto",
        "Risco financeiro alto",
        "Ausência de política aplicável",
      ],
      regra_acionada: "ESC-002",
      revisao_humana: true,
    },
  },
  metadata: {
    request_id: "550e8400-e29b-41d4-a716-446655440000",
    provider: "mock",
    processed_at: "2026-07-29T12:00:00Z",
  },
};

describe("AnalysisResult", () => {
  it("exibe os cards e permite expandir o JSON", async () => {
    const user = userEvent.setup();
    render(<AnalysisResult result={result} />);

    expect(screen.getByText("Análise concluída")).toBeInTheDocument();
    expect(screen.getByText("Cobrança Indevida")).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Análise de risco" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Risco geral: Crítico")).toBeInTheDocument();
    expect(screen.getByText("Menção externa: Banco Central")).toBeInTheDocument();
    expect(
      screen.getByText(/Nenhuma política aplicável foi encontrada/),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Decisão de escalação" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Compliance")).toBeInTheDocument();
    expect(screen.getByText("ESC-002")).toBeInTheDocument();
    expect(screen.getByText("Obrigatória")).toBeInTheDocument();
    expect(screen.queryByText(/"request_id"/)).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Exibir JSON" }));

    expect(screen.getByText(/"request_id"/)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Ocultar JSON" }),
    ).toHaveAttribute("aria-expanded", "true");
  });

  it("copia o envelope completo", async () => {
    const user = userEvent.setup();
    const writeText = vi
      .spyOn(navigator.clipboard, "writeText")
      .mockResolvedValue(undefined);
    render(<AnalysisResult result={result} />);

    await user.click(screen.getByRole("button", { name: "Copiar JSON" }));

    expect(writeText).toHaveBeenCalledWith(JSON.stringify(result, null, 2));
    expect(
      screen.getByRole("button", { name: "JSON copiado!" }),
    ).toBeInTheDocument();
  });

  it("exibe evidências e o estado consistente sem escalação", () => {
    const noEscalationResult: ComplaintAnalysisResponse = {
      ...result,
      analysis: {
        ...result.analysis,
        risco: {
          fraude: "Baixo",
          regulatorio: "Médio",
          financeiro: "Baixo",
          reputacional: "Baixo",
          privacidade: "Baixo",
          fatores_detectados: [],
          evidencias: [
            {
              politica_id: "POL-ATEND-001",
              trecho_id: "POL-ATEND-001#chunk-02",
              justificativa: "A política cobre o fluxo normal de atendimento.",
            },
          ],
          sinais_detectados: {
            risco_juridico_explicito: false,
            mencoes_externas: [],
          },
          nivel_geral: "Médio",
        },
        escalacao: {
          necessaria: false,
          nivel: "Sem escalação",
          destino: null,
          motivos: [],
          regra_acionada: "ESC-008",
          revisao_humana: false,
        },
      },
    };

    render(<AnalysisResult result={noEscalationResult} />);

    expect(screen.getByText("POL-ATEND-001")).toBeInTheDocument();
    expect(screen.getByText("POL-ATEND-001#chunk-02")).toBeInTheDocument();
    expect(
      screen.getByText("A política cobre o fluxo normal de atendimento."),
    ).toBeInTheDocument();
    expect(screen.getByText("Sem escalação")).toBeInTheDocument();
    expect(screen.getByText("Não aplicável")).toBeInTheDocument();
    expect(screen.getByText("Não necessária")).toBeInTheDocument();
    expect(
      screen.getByText("Nenhum motivo de escalação foi identificado."),
    ).toBeInTheDocument();
  });
});
