import { useState } from "react";

import { PageHeader } from "@/components/common/PageHeader";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { useToast } from "@/app/providers/ToastProvider";
import { ProductTable } from "@/features/products/components/ProductTable";
import { ProductFormModal } from "@/features/products/components/ProductFormModal";
import { useDeleteProduct } from "@/features/products/hooks/useProductMutations";
import { isApiError } from "@/types/api";
import type { Product } from "@/types/product";

export function ProductsPage() {
  const toast = useToast();
  const deleteMutation = useDeleteProduct();

  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<Product | undefined>(undefined);
  const [deleting, setDeleting] = useState<Product | null>(null);

  const openCreate = () => {
    setEditing(undefined);
    setFormOpen(true);
  };

  const openEdit = (product: Product) => {
    setEditing(product);
    setFormOpen(true);
  };

  const closeForm = () => {
    setFormOpen(false);
    setEditing(undefined);
  };

  const confirmDelete = async () => {
    if (!deleting) {
      return;
    }
    try {
      await deleteMutation.mutateAsync(deleting.id);
      toast.success("Product deleted");
      setDeleting(null);
    } catch (error) {
      toast.error(
        isApiError(error) ? error.detail : "Failed to delete product.",
      );
    }
  };

  return (
    <section>
      <PageHeader
        title="Products"
        description="Manage your product catalog and stock levels."
        actions={<Button onClick={openCreate}>Add product</Button>}
      />

      <ProductTable
        onCreate={openCreate}
        onEdit={openEdit}
        onDelete={(product) => setDeleting(product)}
      />

      <ProductFormModal
        open={formOpen}
        onClose={closeForm}
        product={editing}
      />

      <ConfirmDialog
        open={Boolean(deleting)}
        title="Delete product"
        message={
          deleting
            ? `Delete "${deleting.name}"? This action cannot be undone.`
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
