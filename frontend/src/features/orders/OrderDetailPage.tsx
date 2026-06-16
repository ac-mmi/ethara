import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { PageHeader } from "@/components/common/PageHeader";
import { ErrorState } from "@/components/common/ErrorState";
import { Currency } from "@/components/common/Currency";
import { Button } from "@/components/ui/Button";
import { Card, CardBody } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { useToast } from "@/app/providers/ToastProvider";
import { useOrderDetail } from "@/features/orders/hooks/useOrderDetail";
import { useDeleteOrder } from "@/features/orders/hooks/useOrderMutations";
import { OrderItemsTable } from "@/features/orders/components/OrderItemsTable";
import { paths } from "@/app/routes/paths";
import { formatDate } from "@/lib/format";
import { isApiError } from "@/types/api";
import type { OrderDetail } from "@/types/order";

interface OrderDetailHeaderProps {
  order: OrderDetail;
}

function OrderDetailHeader({ order }: OrderDetailHeaderProps) {
  return (
    <Card>
      <CardBody>
        <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <dt className="text-sm font-medium text-gray-500">Customer</dt>
            <dd className="mt-1 text-sm font-medium text-gray-900">
              {order.customer.full_name}
            </dd>
            <dd className="text-sm text-gray-500">{order.customer.email}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-500">Created</dt>
            <dd className="mt-1 text-sm text-gray-900">
              {formatDate(order.created_at)}
            </dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-500">Items</dt>
            <dd className="mt-1 text-sm text-gray-900">{order.items.length}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-gray-500">Total</dt>
            <dd className="mt-1 text-lg font-semibold text-gray-900">
              <Currency value={order.total_amount} />
            </dd>
          </div>
        </dl>
      </CardBody>
    </Card>
  );
}

export function OrderDetailPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const navigate = useNavigate();
  const toast = useToast();

  const numericId = Number(orderId);
  const isValidId = Number.isInteger(numericId) && numericId > 0;

  const { data, isLoading, isError, error, refetch } = useOrderDetail(
    numericId,
    isValidId,
  );

  const deleteMutation = useDeleteOrder();
  const [confirmOpen, setConfirmOpen] = useState(false);

  const confirmDelete = async () => {
    try {
      await deleteMutation.mutateAsync(numericId);
      toast.success("Order deleted");
      navigate(paths.orders);
    } catch (deleteError) {
      toast.error(
        isApiError(deleteError) ? deleteError.detail : "Failed to delete order.",
      );
    }
  };

  if (!isValidId) {
    return (
      <ErrorState
        title="Invalid order"
        message="The order identifier in the URL is not valid."
      />
    );
  }

  return (
    <section>
      <PageHeader
        title={`Order #${numericId}`}
        description="Line items and customer details for this order."
        actions={
          <>
            <Button variant="secondary" onClick={() => navigate(paths.orders)}>
              Back to orders
            </Button>
            <Button
              variant="danger"
              onClick={() => setConfirmOpen(true)}
              disabled={!data}
            >
              Delete order
            </Button>
          </>
        }
      />

      {isLoading ? (
        <div className="flex items-center justify-center py-16">
          <Spinner />
        </div>
      ) : isError ? (
        <ErrorState
          message={
            isApiError(error)
              ? error.detail
              : "We couldn't load this order. Please try again."
          }
          onRetry={() => refetch()}
        />
      ) : data ? (
        <div className="space-y-6">
          <OrderDetailHeader order={data} />

          <Card>
            <CardBody className="p-0">
              <OrderItemsTable items={data.items} />
            </CardBody>
          </Card>
        </div>
      ) : null}

      <ConfirmDialog
        open={confirmOpen}
        title="Delete order"
        message={`Delete order #${numericId}? Inventory will be restored and this cannot be undone.`}
        confirmLabel="Delete"
        loading={deleteMutation.isPending}
        onConfirm={confirmDelete}
        onCancel={() => setConfirmOpen(false)}
      />

      <p className="mt-6 text-sm text-gray-500">
        <Link to={paths.orders} className="text-brand-600 hover:underline">
          &larr; All orders
        </Link>
      </p>
    </section>
  );
}
