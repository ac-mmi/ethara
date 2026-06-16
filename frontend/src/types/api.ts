export interface ApiError {
  status: number;
  code: string | null;
  detail: string;
}

export function isApiError(value: unknown): value is ApiError {
  return (
    typeof value === "object" &&
    value !== null &&
    "status" in value &&
    "detail" in value &&
    typeof (value as ApiError).detail === "string"
  );
}
