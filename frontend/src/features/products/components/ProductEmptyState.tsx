import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/common/EmptyState";

interface ProductEmptyStateProps {
  onCreate?: () => void;
}

export function ProductEmptyState({ onCreate }: ProductEmptyStateProps) {
  return (
    <EmptyState
      title="No products yet"
      description="Create your first product to start managing inventory."
      action={
        onCreate ? (
          <Button onClick={onCreate}>Add product</Button>
        ) : undefined
      }
    />
  );
}
