import { http } from "@/api/http";
import type {
  Product,
  ProductCreateInput,
  ProductUpdateInput,
} from "@/types/product";

export const productsApi = {
  list: () => http.get<Product[]>("/products").then((res) => res.data),
  get: (id: number) =>
    http.get<Product>(`/products/${id}`).then((res) => res.data),
  create: (payload: ProductCreateInput) =>
    http.post<Product>("/products", payload).then((res) => res.data),
  update: (id: number, payload: ProductUpdateInput) =>
    http.put<Product>(`/products/${id}`, payload).then((res) => res.data),
  remove: (id: number) =>
    http.delete<void>(`/products/${id}`).then((res) => res.data),
};
