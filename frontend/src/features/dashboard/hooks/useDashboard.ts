import { useQuery } from "@tanstack/react-query";

import { customersApi } from "@/api/customers.api";
import { ordersApi } from "@/api/orders.api";
import { productsApi } from "@/api/products.api";
import { queryKeys } from "@/app/query/keys";
import { LOW_STOCK_THRESHOLD } from "@/lib/constants";
import type { ApiError } from "@/types/api";
import type { Customer } from "@/types/customer";
import type { OrderListItem } from "@/types/order";
import type { Product } from "@/types/product";

export interface DashboardStats {
  totalProducts: number;
  totalCustomers: number;
  totalOrders: number;
  lowStockProducts: Product[];
}

export function useDashboard(lowStockThreshold = LOW_STOCK_THRESHOLD) {
  const productsQuery = useQuery<Product[], ApiError>({
    queryKey: queryKeys.products.all(),
    queryFn: () => productsApi.list(),
  });

  const customersQuery = useQuery<Customer[], ApiError>({
    queryKey: queryKeys.customers.all(),
    queryFn: () => customersApi.list(),
  });

  const ordersQuery = useQuery<OrderListItem[], ApiError>({
    queryKey: queryKeys.orders.all(),
    queryFn: () => ordersApi.list(),
  });

  const products = productsQuery.data ?? [];
  const lowStockProducts = products.filter(
    (product) => product.quantity_in_stock <= lowStockThreshold,
  );

  const stats: DashboardStats = {
    totalProducts: products.length,
    totalCustomers: customersQuery.data?.length ?? 0,
    totalOrders: ordersQuery.data?.length ?? 0,
    lowStockProducts,
  };

  return {
    stats,
    isLoading:
      productsQuery.isLoading ||
      customersQuery.isLoading ||
      ordersQuery.isLoading,
    isError:
      productsQuery.isError || customersQuery.isError || ordersQuery.isError,
    error:
      productsQuery.error ?? customersQuery.error ?? ordersQuery.error ?? null,
    refetch: () => {
      void productsQuery.refetch();
      void customersQuery.refetch();
      void ordersQuery.refetch();
    },
  };
}
