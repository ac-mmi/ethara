import { useState } from "react";

import { PageHeader } from "@/components/common/PageHeader";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { useToast } from "@/app/providers/ToastProvider";
import { CustomerTable } from "@/features/customers/components/CustomerTable";
import { CustomerFormModal } from "@/features/customers/components/CustomerFormModal";
import { useDeleteCustomer } from "@/features/customers/hooks/useCustomerMutations";
import { isApiError } from "@/types/api";
import type { Customer } from "@/types/customer";

export function CustomersPage() {
  const toast = useToast();
  const deleteMutation = useDeleteCustomer();

  const [formOpen, setFormOpen] = useState(false);
  const [deleting, setDeleting] = useState<Customer | null>(null);

  const confirmDelete = async () => {
    if (!deleting) {
      return;
    }
    try {
      await deleteMutation.mutateAsync(deleting.id);
      toast.success("Customer deleted");
      setDeleting(null);
    } catch (error) {
      toast.error(
        isApiError(error) ? error.detail : "Failed to delete customer.",
      );
    }
  };

  return (
    <section>
      <PageHeader
        title="Customers"
        description="Manage the customers who place orders."
        actions={<Button onClick={() => setFormOpen(true)}>Add customer</Button>}
      />

      <CustomerTable
        onCreate={() => setFormOpen(true)}
        onDelete={(customer) => setDeleting(customer)}
      />

      <CustomerFormModal open={formOpen} onClose={() => setFormOpen(false)} />

      <ConfirmDialog
        open={Boolean(deleting)}
        title="Delete customer"
        message={
          deleting
            ? `Delete "${deleting.full_name}"? This action cannot be undone.`
            : ""
        }
        confirmLabel="Delete"
        loading={deleteMutation.isPending}
        onConfirm={confirmDelete}
        onCancel={() => setDeleting(null)}
      />
    </section>
  );
}
