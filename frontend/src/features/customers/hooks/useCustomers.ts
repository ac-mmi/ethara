import { useQuery } from "@tanstack/react-query";

import { customersApi } from "@/api/customers.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type { Customer } from "@/types/customer";

export function useCustomers() {
  return useQuery<Customer[], ApiError>({
    queryKey: queryKeys.customers.all(),
    queryFn: () => customersApi.list(),
  });
}

export function useCustomer(id: number, enabled = true) {
  return useQuery<Customer, ApiError>({
    queryKey: queryKeys.customers.detail(id),
    queryFn: () => customersApi.get(id),
    enabled: enabled && Number.isFinite(id),
  });
}
