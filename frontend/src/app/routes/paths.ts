export const paths = {
  dashboard: "/",
  products: "/products",
  customers: "/customers",
  orders: "/orders",
  orderDetail: (orderId: number | string = ":orderId") => `/orders/${orderId}`,
  notFound: "*",
} as const;
