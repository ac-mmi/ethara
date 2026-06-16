import { useQuery } from "@tanstack/react-query";

import { ordersApi } from "@/api/orders.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type { OrderDetail } from "@/types/order";

export function useOrderDetail(id: number, enabled = true) {
  return useQuery<OrderDetail, ApiError>({
    queryKey: queryKeys.orders.detail(id),
    queryFn: () => ordersApi.get(id),
    enabled: enabled && Number.isFinite(id),
  });
}
