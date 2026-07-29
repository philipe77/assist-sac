import { render, screen } from "@testing-library/react";

import { Header } from "../src/shared/components/Header";

describe("Header", () => {
  it("exibe API disponível após health check", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          status: "ok",
          environment: "test",
          provider: "mock",
        }),
        { status: 200, headers: { "Content-Type": "application/json" } },
      ),
    );

    render(<Header />);

    expect(await screen.findByText("API disponível")).toBeInTheDocument();
  });

  it("exibe API indisponível quando o health check falha", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new Error("offline"));

    render(<Header />);

    expect(await screen.findByText("API indisponível")).toBeInTheDocument();
  });
});
