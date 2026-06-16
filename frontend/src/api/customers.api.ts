import { http } from "@/api/http";
import type { Customer, CustomerCreateInput } from "@/types/customer";

export const customersApi = {
  list: () => http.get<Customer[]>("/customers").then((res) => res.data),
  get: (id: number) =>
    http.get<Customer>(`/customers/${id}`).then((res) => res.data),
  create: (payload: CustomerCreateInput) =>
    http.post<Customer>("/customers", payload).then((res) => res.data),
  remove: (id: number) =>
    http.delete<void>(`/customers/${id}`).then((res) => res.data),
};
