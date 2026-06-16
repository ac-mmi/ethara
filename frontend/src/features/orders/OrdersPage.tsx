import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { useToast } from "@/app/providers/ToastProvider";
import { OrderTable } from "@/features/orders/components/OrderTable";
import { CreateOrderModal } from "@/features/orders/components/CreateOrderModal";
import { useDeleteOrder } from "@/features/orders/hooks/useOrderMutations";
import { paths } from "@/app/routes/paths";
import { isApiError } from "@/types/api";
import type { OrderListItem } from "@/types/order";

export function OrdersPage() {
  const toast = useToast();
  const navigate = useNavigate();
  const deleteMutation = useDeleteOrder();

  const [createOpen, setCreateOpen] = useState(false);
  const [deleting, setDeleting] = useState<OrderListItem | null>(null);

  const confirmDelete = async () => {
    if (!deleting) {
      return;
    }
    try {
      await deleteMutation.mutateAsync(deleting.id);
      toast.success("Order deleted");
      setDeleting(null);
    } catch (error) {
      toast.error(isApiError(error) ? error.detail : "Failed to delete order.");
    }
  };

  return (
    <section>
      <PageHeader
        title="Orders"
        description="Review sales orders and their impact on inventory."
        actions={<Button onClick={() => setCreateOpen(true)}>Create order</Button>}
      />

      <OrderTable
        onCreate={() => setCreateOpen(true)}
        onView={(order) => navigate(paths.orderDetail(order.id))}
        onDelete={(order) => setDeleting(order)}
      />

      <CreateOrderModal open={createOpen} onClose={() => setCreateOpen(false)} />

      <ConfirmDialog
        open={Boolean(deleting)}
        title="Delete order"
        message={
          deleting
            ? `Delete order #${deleting.id}? Inventory will be restored and this cannot be undone.`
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
