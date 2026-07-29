import { useCallback, useEffect, useState } from "react";

import { NavLink } from "../../../app/navigation";
import { httpClient } from "../../api/httpClient";
import { environment } from "../../config/environment";
import { Badge } from "../Badge";

interface HealthResponse {
  status: "ok";
  environment: string;
  provider: string;
}

type ApiStatus = "checking" | "online" | "offline";

const navItems = [
  { to: "/", label: "Analisar" },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/lote", label: "Processamento em lote" },
];

export function Header() {
  const [apiStatus, setApiStatus] = useState<ApiStatus>("checking");

  const checkHealth = useCallback(async () => {
    try {
      await httpClient<HealthResponse>("/health", { timeoutMs: 4_000 });
      setApiStatus("online");
    } catch {
      setApiStatus("offline");
    }
  }, []);

  useEffect(() => {
    void checkHealth();
    const interval = window.setInterval(checkHealth, 30_000);
    return () => window.clearInterval(interval);
  }, [checkHealth]);

  const statusCopy = {
    checking: "Verificando API",
    online: "API disponível",
    offline: "API indisponível",
  }[apiStatus];

  return (
    <header className="border-b border-white/10 bg-[#071b18] text-white">
      <div className="mx-auto max-w-[1180px] px-4 sm:px-6 lg:px-8">
        <div className="flex min-h-20 flex-wrap items-center justify-between gap-4 py-4">
          <NavLink
            to="/"
            className="flex items-center gap-3 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-emerald-400"
            aria-label="FinGuard — início"
          >
            <span className="grid size-10 place-items-center rounded-xl bg-emerald-400 text-emerald-950 shadow-[0_8px_24px_rgba(52,211,153,0.25)]">
              <svg
                aria-hidden="true"
                className="size-6"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M12 3 4.5 6v5.2c0 4.6 3.1 8.1 7.5 9.8 4.4-1.7 7.5-5.2 7.5-9.8V6L12 3Z"
                />
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="m9 12 2 2 4-5"
                />
              </svg>
            </span>
            <span>
              <span className="block text-lg font-extrabold tracking-tight">
                FinGuard
              </span>
              <span className="block text-[11px] font-medium text-emerald-100/65">
                Inteligência para reclamações
              </span>
            </span>
          </NavLink>

          <div className="flex items-center gap-2">
            <Badge>{environment.appEnvironment}</Badge>
            <span className="inline-flex items-center gap-2 rounded-full bg-white/8 px-3 py-1.5 text-xs font-semibold text-slate-200 ring-1 ring-inset ring-white/10">
              <span
                className={`size-2 rounded-full ${
                  apiStatus === "online"
                    ? "bg-emerald-400"
                    : apiStatus === "offline"
                      ? "bg-rose-400"
                      : "animate-pulse bg-amber-300"
                }`}
              />
              {statusCopy}
            </span>
          </div>
        </div>

        <nav aria-label="Navegação principal" className="-mb-px flex gap-6 overflow-x-auto">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `shrink-0 border-b-2 px-1 pb-3 text-sm font-semibold transition ${
                  isActive
                    ? "border-emerald-400 text-emerald-300"
                    : "border-transparent text-slate-400 hover:text-white"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
