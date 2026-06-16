import { useMutation, useQueryClient } from "@tanstack/react-query";

import { productsApi } from "@/api/products.api";
import { queryKeys } from "@/app/query/keys";
import type { ApiError } from "@/types/api";
import type {
  Product,
  ProductCreateInput,
  ProductUpdateInput,
} from "@/types/product";

export function useCreateProduct() {
  const queryClient = useQueryClient();

  return useMutation<Product, ApiError, ProductCreateInput>({
    mutationFn: (payload) => productsApi.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.products.all() });
    },
  });
}

export function useUpdateProduct(id: number) {
  const queryClient = useQueryClient();

  return useMutation<Product, ApiError, ProductUpdateInput>({
    mutationFn: (payload) => productsApi.update(id, payload),
    onSuccess: (product) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.products.all() });
      queryClient.setQueryData(queryKeys.products.detail(id), product);
    },
  });
}

export function useDeleteProduct() {
  const queryClient = useQueryClient();

  return useMutation<void, ApiError, number>({
    mutationFn: (id) => productsApi.remove(id),
    onSuccess: (_data, id) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.products.all() });
      queryClient.removeQueries({ queryKey: queryKeys.products.detail(id) });
    },
  });
}
