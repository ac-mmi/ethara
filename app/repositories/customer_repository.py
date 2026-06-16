from __future__ import annotations

from sqlalchemy import delete, exists, select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.order import Order


class CustomerRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, customer_id: int) -> Customer | None:
        stmt = select(Customer).where(Customer.id == customer_id)
        return self._session.scalars(stmt).first()

    def get_by_email(self, email: str) -> Customer | None:
        stmt = select(Customer).where(Customer.email == email)
        return self._session.scalars(stmt).first()

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Customer]:
        stmt = (
            select(Customer)
            .order_by(Customer.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self._session.scalars(stmt).all())

    def create(self, customer: Customer) -> Customer:
        self._session.add(customer)
        self._session.flush()
        self._session.refresh(customer)
        return customer

    def delete(self, customer_id: int) -> bool:
        stmt = delete(Customer).where(Customer.id == customer_id)
        result = self._session.execute(stmt)
        return result.rowcount > 0

    def has_orders(self, customer_id: int) -> bool:
        stmt = select(exists().where(Order.customer_id == customer_id))
        return bool(self._session.scalar(stmt))
