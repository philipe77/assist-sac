const configuredApiUrl =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export const environment = {
  apiUrl: configuredApiUrl.replace(/\/$/, ""),
  appEnvironment: import.meta.env.VITE_APP_ENV ?? "Desenvolvimento",
} as const;

