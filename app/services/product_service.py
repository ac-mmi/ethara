from __future__ import annotations

from decimal import Decimal

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models.order_item import OrderItem
from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.services.exceptions import (
    DeleteBlockedError,
    DuplicateSkuError,
    NegativeInventoryError,
    NegativePriceError,
    NotFoundError,
)


class ProductService:
    def __init__(self, session: Session, product_repository: ProductRepository) -> None:
        self._session = session
        self._products = product_repository

    def get(self, product_id: int) -> Product:
        product = self._products.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Product", product_id)
        return product

    def list(self, *, skip: int = 0, limit: int = 100) -> list[Product]:
        return self._products.list(skip=skip, limit=limit)

    def create(
        self,
        *,
        name: str,
        sku: str,
        price: Decimal,
        quantity_in_stock: int,
    ) -> Product:
        self._validate_price(price)
        self._validate_inventory(quantity_in_stock)
        self._ensure_sku_unique(sku)

        product = Product(
            name=name,
            sku=sku,
            price=price,
            quantity_in_stock=quantity_in_stock,
        )
        return self._products.create(product)

    def update(
        self,
        product_id: int,
        *,
        name: str,
        sku: str,
        price: Decimal,
        quantity_in_stock: int,
    ) -> Product:
        product = self._products.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Product", product_id)

        self._validate_price(price)
        self._validate_inventory(quantity_in_stock)
        self._ensure_sku_unique(sku, exclude_product_id=product_id)

        product.name = name
        product.sku = sku
        product.price = price
        product.quantity_in_stock = quantity_in_stock
        return self._products.update(product)

    def delete(self, product_id: int) -> None:
        product = self._products.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Product", product_id)

        if self._has_order_items(product_id):
            raise DeleteBlockedError("Product", "product is referenced by order items")

        deleted = self._products.delete(product_id)
        if not deleted:
            raise NotFoundError("Product", product_id)

    def _validate_price(self, price: Decimal) -> None:
        if price < 0:
            raise NegativePriceError(price)

    def _validate_inventory(self, quantity_in_stock: int) -> None:
        if quantity_in_stock < 0:
            raise NegativeInventoryError(quantity_in_stock)

    def _ensure_sku_unique(self, sku: str, *, exclude_product_id: int | None = None) -> None:
        existing = self._products.get_by_sku(sku)
        if existing is not None and existing.id != exclude_product_id:
            raise DuplicateSkuError(sku)

    def _has_order_items(self, product_id: int) -> bool:
        stmt = select(exists().where(OrderItem.product_id == product_id))
        return bool(self._session.scalar(stmt))
