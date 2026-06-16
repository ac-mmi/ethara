import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/common/EmptyState";

interface OrderEmptyStateProps {
  onCreate?: () => void;
}

export function OrderEmptyState({ onCreate }: OrderEmptyStateProps) {
  return (
    <EmptyState
      title="No orders yet"
      description="Create an order to start tracking sales and inventory."
      action={
        onCreate ? <Button onClick={onCreate}>Create order</Button> : undefined
      }
    />
  );
}
