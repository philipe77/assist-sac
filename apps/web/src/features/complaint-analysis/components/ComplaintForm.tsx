import { useState, type FormEvent } from "react";

import { Button } from "../../../shared/components/Button";
import { Spinner } from "../../../shared/components/Spinner";

const MIN_LENGTH = 10;
const MAX_LENGTH = 5000;

const quickExamples = [
  {
    label: "Cobrança no cartão",
    text: "Identifiquei uma cobrança que não reconheço na fatura do meu cartão de crédito e preciso que ela seja analisada com urgência.",
  },
  {
    label: "Pix não reconhecido",
    text: "Foi realizado um Pix na minha conta que eu não reconheço. Estou preocupado e quero bloquear novas transações imediatamente.",
  },
  {
    label: "Atendimento",
    text: "Tentei resolver um problema na agência e pelo telefone, mas nenhum atendente conseguiu concluir o meu atendimento.",
  },
];

interface ComplaintFormProps {
  isLoading: boolean;
  onSubmit: (text: string) => void | Promise<void>;
}

export function ComplaintForm({ isLoading, onSubmit }: ComplaintFormProps) {
  const [text, setText] = useState("");
  const [validationError, setValidationError] = useState<string | null>(null);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const normalizedText = text.trim();

    if (normalizedText.length < MIN_LENGTH) {
      setValidationError(
        `Descreva a reclamação usando pelo menos ${MIN_LENGTH} caracteres.`,
      );
      return;
    }

    setValidationError(null);
    void onSubmit(normalizedText);
  }

  function selectExample(example: string) {
    setText(example);
    setValidationError(null);
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <div className="mb-6 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="mb-2 text-xs font-bold uppercase tracking-[0.18em] text-emerald-700">
            Análise inteligente
          </p>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-950 sm:text-3xl">
            Nova reclamação
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
            Cole o relato do cliente para identificar contexto, sentimento e
            prioridade em poucos segundos.
          </p>
        </div>
        <span className="hidden rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700 sm:inline-flex">
          Dados não persistidos
        </span>
      </div>

      <div>
        <label htmlFor="complaint" className="sr-only">
          Texto da reclamação
        </label>
        <textarea
          id="complaint"
          value={text}
          maxLength={MAX_LENGTH}
          disabled={isLoading}
          onChange={(event) => {
            setText(event.target.value);
            if (validationError) setValidationError(null);
          }}
          placeholder="Descreva aqui a reclamação recebida do cliente..."
          aria-describedby="complaint-help complaint-error"
          aria-invalid={Boolean(validationError)}
          className="min-h-48 w-full resize-y rounded-2xl border border-slate-200 bg-slate-50/70 px-5 py-4 text-base leading-7 text-slate-900 outline-none transition placeholder:text-slate-400 hover:border-slate-300 focus:border-emerald-400 focus:bg-white focus:ring-4 focus:ring-emerald-100 disabled:cursor-not-allowed disabled:opacity-70"
        />
        <div className="mt-2 flex min-h-5 items-center justify-between gap-4 text-xs">
          <span id="complaint-error" className="font-semibold text-rose-600">
            {validationError}
          </span>
          <span
            id="complaint-help"
            className={`ml-auto tabular-nums ${
              text.length > MAX_LENGTH * 0.9
                ? "font-bold text-amber-700"
                : "text-slate-500"
            }`}
          >
            {text.length.toLocaleString("pt-BR")}/{MAX_LENGTH.toLocaleString("pt-BR")}
          </span>
        </div>
      </div>

      <div className="mt-5 flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="mb-2 text-xs font-bold text-slate-500">
            Exemplos rápidos
          </p>
          <div className="flex flex-wrap gap-2">
            {quickExamples.map((example) => (
              <button
                key={example.label}
                type="button"
                disabled={isLoading}
                onClick={() => selectExample(example.text)}
                className="rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-600 transition hover:border-emerald-300 hover:bg-emerald-50 hover:text-emerald-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-500 disabled:opacity-50"
              >
                {example.label}
              </button>
            ))}
          </div>
        </div>

        <Button
          type="submit"
          disabled={isLoading}
          className="w-full shrink-0 sm:w-auto"
        >
          {isLoading ? (
            <>
              <Spinner />
              Analisando reclamação...
            </>
          ) : (
            <>
              <svg
                aria-hidden="true"
                className="size-4"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                strokeWidth="2"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="m9.8 16.7-4.5-4.5 1.4-1.4 3.1 3.1 7.5-7.5 1.4 1.4-8.9 8.9Z"
                />
              </svg>
              Analisar reclamação
            </>
          )}
        </Button>
      </div>
    </form>
  );
}

