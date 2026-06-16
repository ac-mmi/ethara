import { useQuery } from "@tanstack/react-query";

import { productsApi } from "@/api/products.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type { Product } from "@/types/product";

export function useProducts() {
  return useQuery<Product[], ApiError>({
    queryKey: queryKeys.products.all(),
    queryFn: () => productsApi.list(),
  });
}

export function useProduct(id: number, enabled = true) {
  return useQuery<Product, ApiError>({
    queryKey: queryKeys.products.detail(id),
    queryFn: () => productsApi.get(id),
    enabled: enabled && Number.isFinite(id),
  });
}
