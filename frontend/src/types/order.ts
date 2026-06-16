import type { Customer } from "@/types/customer";

export interface OrderItem {
  id: number;
  product_id: number;
  quantity: number;
  price_at_purchase: string;
}

export interface OrderListItem {
  id: number;
  customer_id: number;
  total_amount: string;
  created_at: string;
}

export interface OrderDetail extends OrderListItem {
  items: OrderItem[];
  customer: Customer;
}

export interface OrderItemInput {
  product_id: number;
  quantity: number;
}

export interface OrderCreateInput {
  customer_id: number;
  items: OrderItemInput[];
}
