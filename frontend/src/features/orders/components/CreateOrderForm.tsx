import { FormProvider, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import { Select } from "@/components/ui/Select";
import { Button } from "@/components/ui/Button";
import { Spinner } from "@/components/ui/Spinner";
import { useToast } from "@/app/providers/ToastProvider";
import { useProducts } from "@/features/products/hooks/useProducts";
import { useCustomers } from "@/features/customers/hooks/useCustomers";
import { useCreateOrder } from "@/features/orders/hooks/useOrderMutations";
import { OrderItemsEditor } from "@/features/orders/components/OrderItemsEditor";
import {
  createOrderSchema,
  type CreateOrderValues,
} from "@/features/orders/components/createOrderSchema";
import { isApiError } from "@/types/api";

interface CreateOrderFormProps {
  onSuccess: () => void;
  onCancel: () => void;
}

export function CreateOrderForm({ onSuccess, onCancel }: CreateOrderFormProps) {
  const toast = useToast();
  const mutation = useCreateOrder();

  const productsQuery = useProducts();
  const customersQuery = useCustomers();

  const methods = useForm<CreateOrderValues>({
    resolver: zodResolver(createOrderSchema),
    defaultValues: {
      customer_id: 0,
      items: [{ product_id: 0, quantity: 1 }],
    },
  });

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = methods;

  const onSubmit = handleSubmit(async (values) => {
    try {
      await mutation.mutateAsync({
        customer_id: values.customer_id,
        items: values.items.map((item) => ({
          product_id: item.product_id,
          quantity: item.quantity,
        })),
      });
      toast.success("Order created");
      onSuccess();
    } catch (error) {
      if (isApiError(error)) {
        toast.error(error.detail);
      } else {
        toast.error("Something went wrong. Please try again.");
      }
    }
  });

  const isLoadingOptions = productsQuery.isLoading || customersQuery.isLoading;

  if (isLoadingOptions) {
    return (
      <div className="flex items-center justify-center py-10">
        <Spinner />
      </div>
    );
  }

  return (
    <FormProvider {...methods}>
      <form onSubmit={onSubmit} className="flex flex-col gap-4" noValidate>
        <Select
          label="Customer"
          defaultValue=""
          error={errors.customer_id?.message}
          {...register("customer_id", { valueAsNumber: true })}
        >
          <option value="" disabled>
            Select a customer
          </option>
          {(customersQuery.data ?? []).map((customer) => (
            <option key={customer.id} value={customer.id}>
              {customer.full_name}
            </option>
          ))}
        </Select>

        <OrderItemsEditor products={productsQuery.data ?? []} />

        <div className="mt-2 flex justify-end gap-2">
          <Button
            type="button"
            variant="secondary"
            onClick={onCancel}
            disabled={mutation.isPending}
          >
            Cancel
          </Button>
          <Button type="submit" loading={mutation.isPending}>
            Create order
          </Button>
        </div>
      </form>
    </FormProvider>
  );
}
