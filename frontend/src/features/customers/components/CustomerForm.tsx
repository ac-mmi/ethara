import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { useToast } from "@/app/providers/ToastProvider";
import { useCreateCustomer } from "@/features/customers/hooks/useCustomerMutations";
import { isApiError } from "@/types/api";

const customerSchema = z.object({
  full_name: z.string().trim().min(1, "Full name is required"),
  email: z
    .string()
    .trim()
    .min(1, "Email is required")
    .email("Enter a valid email address"),
  phone: z.string().trim().optional(),
});

type CustomerFormValues = z.infer<typeof customerSchema>;

interface CustomerFormProps {
  onSuccess: () => void;
  onCancel: () => void;
}

export function CustomerForm({ onSuccess, onCancel }: CustomerFormProps) {
  const toast = useToast();
  const mutation = useCreateCustomer();

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<CustomerFormValues>({
    resolver: zodResolver(customerSchema),
    defaultValues: {
      full_name: "",
      email: "",
      phone: "",
    },
  });

  const onSubmit = handleSubmit(async (values) => {
    try {
      await mutation.mutateAsync({
        full_name: values.full_name.trim(),
        email: values.email.trim(),
        phone: values.phone?.trim() ? values.phone.trim() : null,
      });
      toast.success("Customer created");
      onSuccess();
    } catch (error) {
      if (isApiError(error)) {
        if (error.code === "DUPLICATE_EMAIL") {
          setError("email", { message: error.detail });
        }
        toast.error(error.detail);
      } else {
        toast.error("Something went wrong. Please try again.");
      }
    }
  });

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4" noValidate>
      <Input
        label="Full name"
        {...register("full_name")}
        error={errors.full_name?.message}
      />
      <Input
        label="Email"
        type="email"
        {...register("email")}
        error={errors.email?.message}
      />
      <Input
        label="Phone"
        helperText="Optional"
        {...register("phone")}
        error={errors.phone?.message}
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
          Create customer
        </Button>
      </div>
    </form>
  );
}
