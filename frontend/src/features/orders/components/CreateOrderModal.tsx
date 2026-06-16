import { Modal } from "@/components/ui/Modal";
import { CreateOrderForm } from "@/features/orders/components/CreateOrderForm";

interface CreateOrderModalProps {
  open: boolean;
  onClose: () => void;
}

export function CreateOrderModal({ open, onClose }: CreateOrderModalProps) {
  return (
    <Modal open={open} onClose={onClose} title="Create order">
      <CreateOrderForm onSuccess={onClose} onCancel={onClose} />
    </Modal>
  );
}
