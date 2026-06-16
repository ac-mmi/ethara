from __future__ import annotations

from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.services.exceptions import DeleteBlockedError, DuplicateEmailError, NotFoundError


class CustomerService:
    def __init__(self, customer_repository: CustomerRepository) -> None:
        self._customers = customer_repository

    def get(self, customer_id: int) -> Customer:
        customer = self._customers.get_by_id(customer_id)
        if customer is None:
            raise NotFoundError("Customer", customer_id)
        return customer

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Customer]:
        return self._customers.list(skip=skip, limit=limit)

    def create(
        self,
        *,
        full_name: str,
        email: str,
        phone: str | None = None,
    ) -> Customer:
        self._ensure_email_unique(email)

        customer = Customer(
            full_name=full_name,
            email=email,
            phone=phone,
        )
        return self._customers.create(customer)

    def delete(self, customer_id: int) -> None:
        customer = self._customers.get_by_id(customer_id)
        if customer is None:
            raise NotFoundError("Customer", customer_id)

        if self._customers.has_orders(customer_id):
            raise DeleteBlockedError("Customer", "customer has existing orders")

        deleted = self._customers.delete(customer_id)
        if not deleted:
            raise NotFoundError("Customer", customer_id)

    def _ensure_email_unique(self, email: str) -> None:
        existing = self._customers.get_by_email(email)
        if existing is not None:
            raise DuplicateEmailError(email)
