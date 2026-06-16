import { Table, type Column } from "@/components/ui/Table";
import { Currency } from "@/components/common/Currency";
import type { OrderItem } from "@/types/order";

interface OrderItemsTableProps {
  items: OrderItem[];
  isLoading?: boolean;
}

export function OrderItemsTable({ items, isLoading }: OrderItemsTableProps) {
  const columns: Column<OrderItem>[] = [
    {
      key: "product_id",
      header: "Product ID",
      render: (item) => item.product_id,
    },
    {
      key: "quantity",
      header: "Quantity",
      render: (item) => item.quantity,
    },
    {
      key: "price_at_purchase",
      header: "Unit Price",
      render: (item) => <Currency value={item.price_at_purchase} />,
    },
    {
      key: "line_total",
      header: "Line Total",
      headerClassName: "text-right",
      className: "text-right",
      render: (item) => (
        <Currency value={Number(item.price_at_purchase) * item.quantity} />
      ),
    },
  ];

  return (
    <Table<OrderItem>
      columns={columns}
      data={items}
      rowKey={(item) => item.id}
      isLoading={isLoading}
      emptyState={
        <p className="py-6 text-center text-sm text-gray-500">
          This order has no line items.
        </p>
      }
    />
  );
}
