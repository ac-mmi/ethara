import { useQuery } from "@tanstack/react-query";

import { ordersApi } from "@/api/orders.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type { OrderListItem } from "@/types/order";

export function useOrders(customerId?: number) {
  return useQuery<OrderListItem[], ApiError>({
    queryKey: queryKeys.orders.all(
      customerId ? { customerId } : undefined,
    ),
    queryFn: () => ordersApi.list(customerId),
  });
}
