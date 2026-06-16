from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, product_id: int) -> Product | None:
        stmt = select(Product).where(Product.id == product_id)
        return self._session.scalars(stmt).first()

    def get_by_sku(self, sku: str) -> Product | None:
        stmt = select(Product).where(Product.sku == sku)
        return self._session.scalars(stmt).first()

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Product]:
        stmt = (
            select(Product)
            .order_by(Product.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self._session.scalars(stmt).all())

    def create(self, product: Product) -> Product:
        self._session.add(product)
        self._session.flush()
        self._session.refresh(product)
        return product

    def update(self, product: Product) -> Product:
        merged = self._session.merge(product)
        self._session.flush()
        self._session.refresh(merged)
        return merged

    def delete(self, product_id: int) -> bool:
        stmt = delete(Product).where(Product.id == product_id)
        result = self._session.execute(stmt)
        return result.rowcount > 0

    def get_by_ids_for_update(self, product_ids: Sequence[int]) -> list[Product]:
        if not product_ids:
            return []

        stmt = (
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
            .with_for_update()
        )
        return list(self._session.scalars(stmt).all())

    def decrement_stock(self, product_id: int, quantity: int) -> bool:
        stmt = (
            update(Product)
            .where(Product.id == product_id)
            .where(Product.quantity_in_stock >= quantity)
            .values(quantity_in_stock=Product.quantity_in_stock - quantity)
        )
        result = self._session.execute(stmt)
        return result.rowcount > 0

    def increment_stock(self, product_id: int, quantity: int) -> bool:
        stmt = (
            update(Product)
            .where(Product.id == product_id)
            .values(quantity_in_stock=Product.quantity_in_stock + quantity)
        )
        result = self._session.execute(stmt)
        return result.rowcount > 0
