import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { useToast } from "@/app/providers/ToastProvider";
import {
  useCreateProduct,
  useUpdateProduct,
} from "@/features/products/hooks/useProductMutations";
import { isApiError } from "@/types/api";
import type { Product } from "@/types/product";

const productSchema = z.object({
  name: z.string().trim().min(1, "Name is required"),
  sku: z.string().trim().min(1, "SKU is required"),
  price: z
    .number({ invalid_type_error: "Price is required" })
    .min(0, "Price must be 0 or more"),
  quantity_in_stock: z
    .number({ invalid_type_error: "Quantity is required" })
    .int("Quantity must be a whole number")
    .min(0, "Quantity must be 0 or more"),
});

type ProductFormValues = z.infer<typeof productSchema>;

interface ProductFormProps {
  product?: Product;
  onSuccess: () => void;
  onCancel: () => void;
}

export function ProductForm({ product, onSuccess, onCancel }: ProductFormProps) {
  const toast = useToast();
  const isEdit = Boolean(product);

  const createMutation = useCreateProduct();
  const updateMutation = useUpdateProduct(product?.id ?? 0);
  const mutation = isEdit ? updateMutation : createMutation;

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<ProductFormValues>({
    resolver: zodResolver(productSchema),
    defaultValues: {
      name: product?.name ?? "",
      sku: product?.sku ?? "",
      price: product ? Number(product.price) : 0,
      quantity_in_stock: product?.quantity_in_stock ?? 0,
    },
  });

  const onSubmit = handleSubmit(async (values) => {
    try {
      await mutation.mutateAsync({
        name: values.name.trim(),
        sku: values.sku.trim(),
        price: String(values.price),
        quantity_in_stock: values.quantity_in_stock,
      });
      toast.success(isEdit ? "Product updated" : "Product created");
      onSuccess();
    } catch (error) {
      if (isApiError(error)) {
        if (error.code === "DUPLICATE_SKU") {
          setError("sku", { message: error.detail });
        }
        toast.error(error.detail);
      } else {
        toast.error("Something went wrong. Please try again.");
      }
    }
  });

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4" noValidate>
      <Input label="Name" {...register("name")} error={errors.name?.message} />
      <Input label="SKU" {...register("sku")} error={errors.sku?.message} />
      <Input
        label="Price"
        type="number"
        step="0.01"
        min="0"
        {...register("price", { valueAsNumber: true })}
        error={errors.price?.message}
      />
      <Input
        label="Quantity in stock"
        type="number"
        min="0"
        step="1"
        {...register("quantity_in_stock", { valueAsNumber: true })}
        error={errors.quantity_in_stock?.message}
      />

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
          {isEdit ? "Save changes" : "Create product"}
        </Button>
      </div>
    </form>
  );
}
