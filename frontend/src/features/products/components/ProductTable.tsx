import { useProducts } from "@/features/products/hooks/useProducts";
import { Table, type Column } from "@/components/ui/Table";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Currency } from "@/components/common/Currency";
import { ErrorState } from "@/components/common/ErrorState";
import { ProductEmptyState } from "@/features/products/components/ProductEmptyState";
import { LOW_STOCK_THRESHOLD } from "@/lib/constants";
import type { Product } from "@/types/product";

interface ProductTableProps {
  onCreate?: () => void;
  onEdit?: (product: Product) => void;
  onDelete?: (product: Product) => void;
}

export function ProductTable({
  onCreate,
  onEdit,
  onDelete,
}: ProductTableProps) {
  const { data, isLoading, isError, refetch } = useProducts();

  if (isError) {
    return <ErrorState onRetry={() => void refetch()} />;
  }

  const columns: Column<Product>[] = [
    { key: "name", header: "Name", render: (p) => p.name },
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
      render: (p) =>
        p.quantity_in_stock <= LOW_STOCK_THRESHOLD ? (
          <Badge variant="warning">{p.quantity_in_stock} left</Badge>
        ) : (
          <span>{p.quantity_in_stock}</span>
        ),
    },
  ];

  if (onEdit || onDelete) {
    columns.push({
      key: "actions",
      header: <span className="sr-only">Actions</span>,
      headerClassName: "text-right",
      className: "text-right",
      render: (p) => (
        <div className="flex justify-end gap-1">
          {onEdit ? (
            <Button variant="ghost" size="sm" onClick={() => onEdit(p)}>
              Edit
            </Button>
          ) : null}
          {onDelete ? (
            <Button
              variant="ghost"
              size="sm"
              className="text-red-600 hover:bg-red-50"
              onClick={() => onDelete(p)}
            >
              Delete
            </Button>
          ) : null}
        </div>
      ),
    });
  }

  return (
    <Table<Product>
      columns={columns}
      data={data ?? []}
      rowKey={(p) => p.id}
      isLoading={isLoading}
      emptyState={<ProductEmptyState onCreate={onCreate} />}
    />
  );
}
