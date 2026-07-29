import { useEffect, useState } from "react";

import { AnalyzeComplaintPage } from "../pages/AnalyzeComplaintPage/AnalyzeComplaintPage";
import { BatchProcessingPage } from "../pages/BatchProcessingPage/BatchProcessingPage";
import { DashboardPage } from "../pages/DashboardPage/DashboardPage";
import { App } from "./App";
import { NavigationProvider } from "./navigation";

function routeFor(pathname: string) {
  if (pathname === "/dashboard") return <DashboardPage />;
  if (pathname === "/lote") return <BatchProcessingPage />;
  return <AnalyzeComplaintPage />;
}

export function AppRouter() {
  const [pathname, setPathname] = useState(window.location.pathname);

  useEffect(() => {
    const handlePopState = () => setPathname(window.location.pathname);
    window.addEventListener("popstate", handlePopState);
    return () => window.removeEventListener("popstate", handlePopState);
  }, []);

  function navigate(to: string) {
    if (to === pathname) return;
    window.history.pushState({}, "", to);
    setPathname(to);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <NavigationProvider pathname={pathname} navigate={navigate}>
      <App>{routeFor(pathname)}</App>
    </NavigationProvider>
  );
}

