import { useMutation, useQueryClient } from "@tanstack/react-query";

import { customersApi } from "@/api/customers.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type { Customer, CustomerCreateInput } from "@/types/customer";

export function useCreateCustomer() {
  const queryClient = useQueryClient();

  return useMutation<Customer, ApiError, CustomerCreateInput>({
    mutationFn: (payload) => customersApi.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.customers.all() });
    },
  });
}

export function useDeleteCustomer() {
  const queryClient = useQueryClient();

  return useMutation<void, ApiError, number>({
    mutationFn: (id) => customersApi.remove(id),
    onSuccess: (_data, id) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.customers.all() });
      queryClient.removeQueries({ queryKey: queryKeys.customers.detail(id) });
    },
  });
}
