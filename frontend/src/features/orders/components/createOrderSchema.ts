import { z } from "zod";

export const orderItemSchema = z.object({
  product_id: z
    .number({ invalid_type_error: "Select a product" })
    .int()
    .positive("Select a product"),
  quantity: z
    .number({ invalid_type_error: "Quantity is required" })
    .int("Quantity must be a whole number")
    .positive("Quantity must be greater than 0"),
});

export const createOrderSchema = z.object({
  customer_id: z
    .number({ invalid_type_error: "Customer is required" })
    .int()
    .positive("Customer is required"),
  items: z.array(orderItemSchema).min(1, "Add at least one item"),
});

export type CreateOrderValues = z.infer<typeof createOrderSchema>;
