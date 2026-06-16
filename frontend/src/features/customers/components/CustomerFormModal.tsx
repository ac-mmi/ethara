import { Modal } from "@/components/ui/Modal";
import { CustomerForm } from "@/features/customers/components/CustomerForm";

interface CustomerFormModalProps {
  open: boolean;
  onClose: () => void;
}

export function CustomerFormModal({ open, onClose }: CustomerFormModalProps) {
  return (
    <Modal open={open} onClose={onClose} title="Add customer">
      <CustomerForm onSuccess={onClose} onCancel={onClose} />
    </Modal>
  );
}
