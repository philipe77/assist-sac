import type { ReactNode } from "react";

import { Header } from "../shared/components/Header";

interface AppProps {
  children: ReactNode;
}

export function App({ children }: AppProps) {
  return (
    <div className="min-h-screen">
      <Header />
      <main className="mx-auto w-full max-w-[1180px] px-4 pb-16 pt-8 sm:px-6 lg:px-8 lg:pt-12">
        {children}
      </main>
    </div>
  );
}
