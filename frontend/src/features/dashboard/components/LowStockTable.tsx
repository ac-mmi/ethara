import { Table, type Column } from "@/components/ui/Table";
import { Badge } from "@/components/ui/Badge";
import { Currency } from "@/components/common/Currency";
import { EmptyState } from "@/components/common/EmptyState";
import type { Product } from "@/types/product";

interface LowStockTableProps {
  products: Product[];
  isLoading?: boolean;
}

export function LowStockTable({ products, isLoading }: LowStockTableProps) {
  const columns: Column<Product>[] = [
    { key: "name", header: "Product", render: (p) => p.name },
    {
      key: "sku",
      header: "SKU",
      render: (p) => <span className="font-mono text-xs">{p.sku}</span>,
    },
    {
      key: "price",
      header: "Price",
      render: (p) => <Currency value={p.price} />,
    },
    {
      key: "stock",
      header: "Stock",
      headerClassName: "text-right",
      className: "text-right",
      render: (p) => <Badge variant="warning">{p.quantity_in_stock} left</Badge>,
    },
  ];

  return (
    <Table<Product>
      columns={columns}
      data={products}
      rowKey={(p) => p.id}
      isLoading={isLoading}
      loadingRowCount={3}
      emptyState={
        <EmptyState
          title="No low stock products"
          description="All products are above the low stock threshold."
        />
      }
    />
  );
}
