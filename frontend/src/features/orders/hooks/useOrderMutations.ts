import { useMutation, useQueryClient } from "@tanstack/react-query";

import { ordersApi } from "@/api/orders.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type { OrderCreateInput, OrderDetail } from "@/types/order";

/**
 * Creating an order mutates inventory, so product queries are invalidated
 * alongside orders.
 */
export function useCreateOrder() {
  const queryClient = useQueryClient();

  return useMutation<OrderDetail, ApiError, OrderCreateInput>({
    mutationFn: (payload) => ordersApi.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.orders.all() });
      queryClient.invalidateQueries({ queryKey: queryKeys.products.all() });
    },
  });
}

/**
 * Deleting an order restores inventory, so product queries are invalidated too.
 */
export function useDeleteOrder() {
  const queryClient = useQueryClient();

  return useMutation<void, ApiError, number>({
    mutationFn: (id) => ordersApi.remove(id),
    onSuccess: (_data, id) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.orders.all() });
      queryClient.invalidateQueries({ queryKey: queryKeys.products.all() });
      queryClient.removeQueries({ queryKey: queryKeys.orders.detail(id) });
    },
  });
}
