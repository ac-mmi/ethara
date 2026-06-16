import { useOrders } from "@/features/orders/hooks/useOrders";
import { Table, type Column } from "@/components/ui/Table";
import { Button } from "@/components/ui/Button";
import { Currency } from "@/components/common/Currency";
import { ErrorState } from "@/components/common/ErrorState";
import { OrderEmptyState } from "@/features/orders/components/OrderEmptyState";
import { formatDate } from "@/lib/format";
import type { OrderListItem } from "@/types/order";

interface OrderTableProps {
  customerId?: number;
  onCreate?: () => void;
  onView?: (order: OrderListItem) => void;
  onDelete?: (order: OrderListItem) => void;
}

export function OrderTable({
  customerId,
  onCreate,
  onView,
  onDelete,
}: OrderTableProps) {
  const { data, isLoading, isError, refetch } = useOrders(customerId);

  if (isError) {
    return <ErrorState onRetry={() => void refetch()} />;
  }

  const columns: Column<OrderListItem>[] = [
    {
      key: "id",
      header: "Order",
      render: (o) => <span className="font-medium">#{o.id}</span>,
    },
    {
      key: "customer_id",
      header: "Customer ID",
      render: (o) => o.customer_id,
    },
    {
      key: "total_amount",
      header: "Total",
      render: (o) => <Currency value={o.total_amount} />,
    },
    {
      key: "created_at",
      header: "Created",
      render: (o) => (
        <span className="text-gray-500">{formatDate(o.created_at)}</span>
      ),
    },
  ];

  if (onView || onDelete) {
    columns.push({
      key: "actions",
      header: <span className="sr-only">Actions</span>,
      headerClassName: "text-right",
      className: "text-right",
      render: (o) => (
        <div className="flex justify-end gap-1">
          {onView ? (
            <Button
              variant="ghost"
              size="sm"
              onClick={(event) => {
                event.stopPropagation();
                onView(o);
              }}
            >
              View
            </Button>
          ) : null}
          {onDelete ? (
            <Button
              variant="ghost"
              size="sm"
              className="text-red-600 hover:bg-red-50"
              onClick={(event) => {
                event.stopPropagation();
                onDelete(o);
              }}
            >
              Delete
            </Button>
          ) : null}
        </div>
      ),
    });
  }

  return (
    <Table<OrderListItem>
      columns={columns}
      data={data ?? []}
      rowKey={(o) => o.id}
      isLoading={isLoading}
      onRowClick={onView}
      emptyState={<OrderEmptyState onCreate={onCreate} />}
    />
  );
}
