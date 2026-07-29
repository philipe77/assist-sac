import { environment } from "../config/environment";
import { ApiError, type ApiErrorPayload } from "./apiError";

interface RequestOptions extends RequestInit {
  timeoutMs?: number;
}

export async function httpClient<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { timeoutMs = 15_000, ...requestOptions } = options;
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${environment.apiUrl}${path}`, {
      ...requestOptions,
      headers: {
        "Content-Type": "application/json",
        ...requestOptions.headers,
      },
      signal: requestOptions.signal ?? controller.signal,
    });

    const payload = (await response.json().catch(() => ({}))) as
      | T
      | ApiErrorPayload;

    if (!response.ok) {
      const apiPayload = payload as ApiErrorPayload;
      throw new ApiError(
        apiPayload.error?.message ?? "A API não conseguiu processar a solicitação.",
        apiPayload.error?.code ?? "api_error",
        response.status,
        apiPayload.error?.request_id,
      );
    }

    return payload as T;
  } finally {
    window.clearTimeout(timeout);
  }
}

