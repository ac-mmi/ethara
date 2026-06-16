import { PageHeader } from "@/components/common/PageHeader";
import { ErrorState } from "@/components/common/ErrorState";
import { Card, CardHeader, CardBody } from "@/components/ui/Card";
import { useDashboard } from "@/features/dashboard/hooks/useDashboard";
import { StatCard } from "@/features/dashboard/components/StatCard";
import { LowStockTable } from "@/features/dashboard/components/LowStockTable";
import { DashboardSkeleton } from "@/features/dashboard/components/DashboardSkeleton";

export function DashboardPage() {
  const { stats, isLoading, isError, refetch } = useDashboard();

  return (
    <section>
      <PageHeader
        title="Dashboard"
        description="An overview of your inventory and sales activity."
      />

      {isError ? (
        <ErrorState onRetry={() => refetch()} />
      ) : isLoading ? (
        <DashboardSkeleton />
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <StatCard label="Total Products" value={stats.totalProducts} />
            <StatCard label="Total Customers" value={stats.totalCustomers} />
            <StatCard label="Total Orders" value={stats.totalOrders} />
          </div>

          <Card>
            <CardHeader>
              <h2 className="text-base font-semibold text-gray-900">
                Low Stock Products
              </h2>
            </CardHeader>
            <CardBody className="p-0">
              <LowStockTable products={stats.lowStockProducts} />
            </CardBody>
          </Card>
        </div>
      )}
    </section>
  );
}
