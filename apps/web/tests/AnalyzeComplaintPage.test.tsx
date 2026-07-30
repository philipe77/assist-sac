import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { act } from "react";

import { AnalyzeComplaintPage } from "../src/pages/AnalyzeComplaintPage/AnalyzeComplaintPage";
import { analyzeComplaint } from "../src/features/complaint-analysis/api/analyzeComplaint";
import type { ComplaintAnalysisResponse } from "../src/features/complaint-analysis/types/complaintAnalysis.types";
import { ApiError } from "../src/shared/api/apiError";

vi.mock("../src/features/complaint-analysis/api/analyzeComplaint", () => ({
  analyzeComplaint: vi.fn(),
}));

const mockedAnalyze = vi.mocked(analyzeComplaint);

describe("AnalyzeComplaintPage", () => {
  it("percorre o fluxo de carregamento e sucesso", async () => {
    const response: ComplaintAnalysisResponse = {
      analysis: {
        categoria: "Falha Operacional",
        produto: "Pix",
        sentimento: "Negativo",
        urgencia: "Alta",
        resumo: "Cliente relata indisponibilidade no Pix.",
        risco: {
          fraude: "Baixo",
          regulatorio: "Baixo",
          financeiro: "Baixo",
          reputacional: "Baixo",
          privacidade: "Baixo",
          fatores_detectados: [],
          evidencias: [],
          sinais_detectados: {
            risco_juridico_explicito: false,
            mencoes_externas: [],
          },
          nivel_geral: "Baixo",
        },
        escalacao: {
          necessaria: true,
          nivel: "Normal",
          destino: "Atendimento Especializado",
          motivos: ["Ausência de política aplicável"],
          regra_acionada: "ESC-007",
          revisao_humana: true,
        },
      },
      metadata: {
        request_id: "request-123",
        provider: "mock",
        processed_at: "2026-07-29T12:00:00Z",
      },
    };
    let finishRequest: ((value: typeof response) => void) | undefined;
    mockedAnalyze.mockImplementation(
      () =>
        new Promise((resolve) => {
          finishRequest = resolve;
        }),
    );
    const user = userEvent.setup();
    render(<AnalyzeComplaintPage />);

    await user.type(
      screen.getByLabelText("Texto da reclamação"),
      "Meu Pix está bloqueado e não funciona.",
    );
    await user.click(
      screen.getByRole("button", { name: "Analisar reclamação" }),
    );

    expect(
      screen.getByRole("button", { name: /analisando reclamação/i }),
    ).toBeDisabled();
    await act(async () => {
      finishRequest?.(response);
    });
    await waitFor(() =>
      expect(screen.getByText("Análise concluída")).toBeInTheDocument(),
    );
    expect(screen.getByText("Falha Operacional")).toBeInTheDocument();
    expect(screen.getByText("ESC-007")).toBeInTheDocument();
  });

  it("apresenta falhas da API", async () => {
    mockedAnalyze.mockRejectedValue(new Error("falha"));
    const user = userEvent.setup();
    render(<AnalyzeComplaintPage />);

    await user.type(
      screen.getByLabelText("Texto da reclamação"),
      "Uma reclamação suficientemente detalhada.",
    );
    await user.click(
      screen.getByRole("button", { name: "Analisar reclamação" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Não foi possível conectar à API",
    );
  });

  it("apresenta a mensagem quando o guardrail intervém", async () => {
    mockedAnalyze.mockRejectedValue(
      new ApiError(
        "Não foi possível processar essa solicitação porque o conteúdo não atende às regras de segurança do FinGuard.",
        "guardrail_intervened",
        422,
        "guardrail-request",
      ),
    );
    const user = userEvent.setup();
    render(<AnalyzeComplaintPage />);

    await user.type(
      screen.getByLabelText("Texto da reclamação"),
      "Sua piranha, me devolve o dinheiro filha da puta safada",
    );
    await user.click(
      screen.getByRole("button", { name: "Analisar reclamação" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Não foi possível processar essa solicitação porque o conteúdo não atende às regras de segurança do FinGuard.",
    );
    expect(screen.queryByText("Análise concluída")).not.toBeInTheDocument();
  });
});
