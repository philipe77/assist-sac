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
});
