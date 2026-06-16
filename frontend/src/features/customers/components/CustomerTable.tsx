import { useCustomers } from "@/features/customers/hooks/useCustomers";
import { Table, type Column } from "@/components/ui/Table";
import { Button } from "@/components/ui/Button";
import { ErrorState } from "@/components/common/ErrorState";
import { CustomerEmptyState } from "@/features/customers/components/CustomerEmptyState";
import type { Customer } from "@/types/customer";

interface CustomerTableProps {
  onCreate?: () => void;
  onDelete?: (customer: Customer) => void;
}

export function CustomerTable({ onCreate, onDelete }: CustomerTableProps) {
  const { data, isLoading, isError, refetch } = useCustomers();

  if (isError) {
    return <ErrorState onRetry={() => void refetch()} />;
  }

  const columns: Column<Customer>[] = [
    { key: "full_name", header: "Name", render: (c) => c.full_name },
    { key: "email", header: "Email", render: (c) => c.email },
    {
      key: "phone",
      header: "Phone",
      render: (c) => c.phone ?? <span className="text-gray-400">—</span>,
    },
  ];

  if (onDelete) {
    columns.push({
      key: "actions",
      header: <span className="sr-only">Actions</span>,
      headerClassName: "text-right",
      className: "text-right",
      render: (c) => (
        <Button
          variant="ghost"
          size="sm"
          className="text-red-600 hover:bg-red-50"
          onClick={() => onDelete(c)}
        >
          Delete
        </Button>
      ),
    });
  }

  return (
    <Table<Customer>
      columns={columns}
      data={data ?? []}
      rowKey={(c) => c.id}
      isLoading={isLoading}
      emptyState={<CustomerEmptyState onCreate={onCreate} />}
    />
  );
}
