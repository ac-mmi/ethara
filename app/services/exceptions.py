from __future__ import annotations


class DomainError(Exception):
    """Base class for domain-level errors."""


class NotFoundError(DomainError):
    def __init__(self, resource: str, identifier: int | str) -> None:
        self.resource = resource
        self.identifier = identifier
        super().__init__(f"{resource} not found: {identifier}")


class DuplicateSkuError(DomainError):
    def __init__(self, sku: str) -> None:
        self.sku = sku
        super().__init__(f"Product with SKU '{sku}' already exists")


class DuplicateEmailError(DomainError):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"Customer with email '{email}' already exists")


class NegativeInventoryError(DomainError):
    def __init__(self, quantity: int) -> None:
        self.quantity = quantity
        super().__init__(f"Inventory quantity cannot be negative: {quantity}")


class NegativePriceError(DomainError):
    def __init__(self, price: object) -> None:
        self.price = price
        super().__init__(f"Price cannot be negative: {price}")


class NegativeQuantityError(DomainError):
    def __init__(self, quantity: int) -> None:
        self.quantity = quantity
        super().__init__(f"Quantity must be greater than zero: {quantity}")


class InsufficientStockError(DomainError):
    def __init__(self, product_id: int, available: int, requested: int) -> None:
        self.product_id = product_id
        self.available = available
        self.requested = requested
        super().__init__(
            f"Insufficient stock for product {product_id}: "
            f"available={available}, requested={requested}"
        )


class DeleteBlockedError(DomainError):
    def __init__(self, resource: str, reason: str) -> None:
        self.resource = resource
        self.reason = reason
        super().__init__(f"Cannot delete {resource}: {reason}")
