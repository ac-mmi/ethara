import type { ReactNode } from "react";

import { cn } from "@/lib/cn";

export interface Column<T> {
  /** Stable key for the column. */
  key: string;
  header: ReactNode;
  /** Renders the cell content for a given row. */
  render: (row: T) => ReactNode;
  className?: string;
  headerClassName?: string;
}

interface TableProps<T> {
  columns: Column<T>[];
  data: T[];
  rowKey: (row: T) => string | number;
  emptyState?: ReactNode;
  isLoading?: boolean;
  loadingRowCount?: number;
  onRowClick?: (row: T) => void;
  className?: string;
}

export function Table<T>({
  columns,
  data,
  rowKey,
  emptyState,
  isLoading = false,
  loadingRowCount = 5,
  onRowClick,
  className,
}: TableProps<T>) {
  const showEmpty = !isLoading && data.length === 0;

  return (
    <div
      className={cn(
        "overflow-x-auto rounded-lg border border-gray-200 bg-white",
        className,
      )}
    >
      <table className="min-w-full divide-y divide-gray-200 text-sm">
        <thead className="bg-gray-50">
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                scope="col"
                className={cn(
                  "px-4 py-3 text-left font-semibold text-gray-600",
                  column.headerClassName,
                )}
              >
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {isLoading
            ? Array.from({ length: loadingRowCount }).map((_, rowIndex) => (
                <tr key={`skeleton-${rowIndex}`}>
                  {columns.map((column) => (
                    <td key={column.key} className="px-4 py-3">
                      <div className="h-4 w-full animate-pulse rounded bg-gray-200" />
                    </td>
                  ))}
                </tr>
              ))
            : data.map((row) => (
                <tr
                  key={rowKey(row)}
                  onClick={onRowClick ? () => onRowClick(row) : undefined}
                  className={cn(
                    "transition-colors",
                    onRowClick && "cursor-pointer hover:bg-gray-50",
                  )}
                >
                  {columns.map((column) => (
                    <td
                      key={column.key}
                      className={cn(
                        "px-4 py-3 text-gray-700",
                        column.className,
                      )}
                    >
                      {column.render(row)}
                    </td>
                  ))}
                </tr>
              ))}
        </tbody>
      </table>

      {showEmpty ? (
        <div className="p-8">
          {emptyState ?? (
            <p className="text-center text-sm text-gray-500">
              No records found.
            </p>
          )}
        </div>
      ) : null}
    </div>
  );
}
