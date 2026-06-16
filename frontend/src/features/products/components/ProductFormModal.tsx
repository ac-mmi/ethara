import { Modal } from "@/components/ui/Modal";
import { ProductForm } from "@/features/products/components/ProductForm";
import type { Product } from "@/types/product";

interface ProductFormModalProps {
  open: boolean;
  onClose: () => void;
  product?: Product;
}

export function ProductFormModal({
  open,
  onClose,
  product,
}: ProductFormModalProps) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      title={product ? "Edit product" : "Add product"}
    >
      <ProductForm product={product} onSuccess={onClose} onCancel={onClose} />
    </Modal>
  );
}
