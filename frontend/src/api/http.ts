import axios, { AxiosError } from "axios";

import { env } from "@/app/config/env";
import type { ApiError } from "@/types/api";

export const http = axios.create({
  baseURL: env.apiUrl,
  timeout: 15_000,
  headers: {
    "Content-Type": "application/json",
  },
});

interface BackendErrorBody {
  detail?: string;
  code?: string | null;
}

http.interceptors.response.use(
  (response) => response,
  (error: AxiosError<BackendErrorBody>) => {
    const apiError: ApiError = {
      status: error.response?.status ?? 0,
      code: error.response?.data?.code ?? null,
      detail:
        error.response?.data?.detail ??
        error.message ??
        "An unexpected error occurred.",
    };

    return Promise.reject(apiError);
  },
);
