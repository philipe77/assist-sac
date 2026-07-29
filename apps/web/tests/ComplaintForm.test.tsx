import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { ComplaintForm } from "../src/features/complaint-analysis/components/ComplaintForm";

describe("ComplaintForm", () => {
  it("valida o tamanho mínimo antes de enviar", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<ComplaintForm isLoading={false} onSubmit={onSubmit} />);

    await user.type(screen.getByLabelText("Texto da reclamação"), "curto");
    await user.click(
      screen.getByRole("button", { name: "Analisar reclamação" }),
    );

    expect(
      screen.getByText(/pelo menos 10 caracteres/i),
    ).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
    expect(screen.getByText("5/5.000")).toBeInTheDocument();
  });

  it("preenche um exemplo sem enviar automaticamente", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    render(<ComplaintForm isLoading={false} onSubmit={onSubmit} />);

    await user.click(screen.getByRole("button", { name: "Pix não reconhecido" }));

    expect(
      (screen.getByLabelText("Texto da reclamação") as HTMLTextAreaElement).value,
    ).toContain("Pix");
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("bloqueia controles enquanto está analisando", () => {
    render(<ComplaintForm isLoading onSubmit={vi.fn()} />);

    expect(screen.getByLabelText("Texto da reclamação")).toBeDisabled();
    expect(
      screen.getByRole("button", { name: /analisando reclamação/i }),
    ).toBeDisabled();
  });
});
