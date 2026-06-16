import { useFieldArray, useFormContext } from "react-hook-form";

import { Select } from "@/components/ui/Select";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import type { Product } from "@/types/product";
import type { CreateOrderValues } from "@/features/orders/components/createOrderSchema";

interface OrderItemsEditorProps {
  products: Product[];
}

export function OrderItemsEditor({ products }: OrderItemsEditorProps) {
  const {
    control,
    register,
    formState: { errors },
  } = useFormContext<CreateOrderValues>();

  const { fields, append, remove } = useFieldArray({
    control,
    name: "items",
  });

  const itemsError =
    typeof errors.items?.message === "string" ? errors.items.message : undefined;

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-700">Items</span>
        <Button
          type="button"
          variant="secondary"
          size="sm"
          onClick={() => append({ product_id: 0, quantity: 1 })}
        >
          Add item
        </Button>
      </div>

      {itemsError ? <p className="text-sm text-red-600">{itemsError}</p> : null}

      <div className="flex flex-col gap-3">
        {fields.map((field, index) => {
          const productError = errors.items?.[index]?.product_id?.message;
          const quantityError = errors.items?.[index]?.quantity?.message;

          return (
            <div
              key={field.id}
              className="flex flex-col gap-2 rounded-md border border-gray-200 p-3 sm:flex-row sm:items-start"
            >
              <div className="flex-1">
                <Select
                  label="Product"
                  defaultValue=""
                  error={productError}
                  {...register(`items.${index}.product_id`, {
                    valueAsNumber: true,
                  })}
                >
                  <option value="" disabled>
                    Select a product
                  </option>
                  {products.map((product) => (
                    <option key={product.id} value={product.id}>
                      {product.name} ({product.quantity_in_stock} in stock)
                    </option>
                  ))}
                </Select>
              </div>

              <div className="w-full sm:w-28">
                <Input
                  label="Quantity"
                  type="number"
                  min="1"
                  step="1"
                  error={quantityError}
                  {...register(`items.${index}.quantity`, {
                    valueAsNumber: true,
                  })}
                />
              </div>

              <div className="sm:pt-7">
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="text-red-600 hover:bg-red-50"
                  onClick={() => remove(index)}
                  disabled={fields.length === 1}
                >
                  Remove
                </Button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
