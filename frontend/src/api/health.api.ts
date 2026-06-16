import { http } from "@/api/http";

interface HealthResponse {
  status: string;
}

export const healthApi = {
  check: () => http.get<HealthResponse>("/health").then((res) => res.data),
};
