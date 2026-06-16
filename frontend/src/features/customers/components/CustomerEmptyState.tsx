import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/common/EmptyState";

interface CustomerEmptyStateProps {
  onCreate?: () => void;
}

export function CustomerEmptyState({ onCreate }: CustomerEmptyStateProps) {
  return (
    <EmptyState
      title="No customers yet"
      description="Add your first customer to start creating orders."
      action={
        onCreate ? (
          <Button onClick={onCreate}>Add customer</Button>
        ) : undefined
      }
    />
  );
}
