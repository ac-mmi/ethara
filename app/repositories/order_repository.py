from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, order_id: int) -> Order | None:
        stmt = select(Order).where(Order.id == order_id)
        return self._session.scalars(stmt).first()

    def list(
        self,
        *,
        customer_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Order]:
        stmt = select(Order).order_by(Order.id)

        if customer_id is not None:
            stmt = stmt.where(Order.customer_id == customer_id)

        stmt = stmt.offset(skip).limit(limit)
        return list(self._session.scalars(stmt).all())

    def create_with_items(self, order: Order, items: list[OrderItem]) -> Order:
        self._session.add(order)
        self._session.flush()

        for item in items:
            item.order_id = order.id
            self._session.add(item)

        self._session.flush()
        self._session.refresh(order)
        return order

    def delete(self, order_id: int) -> bool:
        items_stmt = delete(OrderItem).where(OrderItem.order_id == order_id)
        self._session.execute(items_stmt)

        order_stmt = delete(Order).where(Order.id == order_id)
        result = self._session.execute(order_stmt)
        return result.rowcount > 0

    def get_items_for_order(self, order_id: int) -> list[OrderItem]:
        stmt = (
            select(OrderItem)
            .where(OrderItem.order_id == order_id)
            .order_by(OrderItem.id)
        )
        return list(self._session.scalars(stmt).all())
