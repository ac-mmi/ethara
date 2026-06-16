import { http } from "@/api/http";
import type {
  OrderCreateInput,
  OrderDetail,
  OrderListItem,
} from "@/types/order";

export const ordersApi = {
  list: (customerId?: number) =>
    http
      .get<OrderListItem[]>("/orders", {
        params: customerId ? { customer_id: customerId } : undefined,
      })
      .then((res) => res.data),
  get: (id: number) =>
    http.get<OrderDetail>(`/orders/${id}`).then((res) => res.data),
  create: (payload: OrderCreateInput) =>
    http.post<OrderDetail>("/orders", payload).then((res) => res.data),
  remove: (id: number) =>
    http.delete<void>(`/orders/${id}`).then((res) => res.data),
};
