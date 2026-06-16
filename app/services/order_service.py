from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.services.exceptions import (
    DomainError,
    InsufficientStockError,
    NegativeQuantityError,
    NotFoundError,
)


@dataclass(frozen=True)
class OrderItemInput:
    product_id: int
    quantity: int


class OrderService:
    def __init__(
        self,
        session: Session,
        order_repository: OrderRepository,
        product_repository: ProductRepository,
        customer_repository: CustomerRepository,
    ) -> None:
        self._session = session
        self._orders = order_repository
        self._products = product_repository
        self._customers = customer_repository

    def get(self, order_id: int) -> Order:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise NotFoundError("Order", order_id)
        return order

    def list(self, *, customer_id: int | None = None, skip: int = 0, limit: int = 100) -> list[Order]:
        return self._orders.list(customer_id=customer_id, skip=skip, limit=limit)

    def get_items(self, order_id: int) -> list[OrderItem]:
        self.get(order_id)
        return self._orders.get_items_for_order(order_id)

    def create_order(self, customer_id: int, items: list[OrderItemInput]) -> Order:
        if not items:
            raise DomainError("Order must contain at least one item")

        merged_items = self._merge_items(items)

        try:
            customer = self._customers.get_by_id(customer_id)
            if customer is None:
                raise NotFoundError("Customer", customer_id)

            product_ids = list(merged_items.keys())
            products = self._products.get_by_ids_for_update(product_ids)
            product_map = {product.id: product for product in products}

            self._validate_products_exist(product_ids, product_map)
            self._validate_inventory(merged_items, product_map)

            total_amount = self._calculate_total(merged_items, product_map)
            order_items = self._build_order_items(merged_items, product_map)

            self._deduct_inventory(merged_items)

            order = Order(customer_id=customer_id, total_amount=total_amount)
            created_order = self._orders.create_with_items(order, order_items)

            self._session.commit()
            return created_order
        except Exception:
            self._session.rollback()
            raise

    def delete_order(self, order_id: int) -> None:
        try:
            order = self._orders.get_by_id(order_id)
            if order is None:
                raise NotFoundError("Order", order_id)

            items = self._orders.get_items_for_order(order_id)
            self._restore_inventory(items)

            deleted = self._orders.delete(order_id)
            if not deleted:
                raise NotFoundError("Order", order_id)

            self._session.commit()
        except Exception:
            self._session.rollback()
            raise

    def _merge_items(self, items: list[OrderItemInput]) -> dict[int, int]:
        merged: dict[int, int] = {}
        for item in items:
            if item.quantity <= 0:
                raise NegativeQuantityError(item.quantity)
            merged[item.product_id] = merged.get(item.product_id, 0) + item.quantity
        return merged

    def _validate_products_exist(
        self,
        product_ids: list[int],
        product_map: dict[int, Product],
    ) -> None:
        for product_id in product_ids:
            if product_id not in product_map:
                raise NotFoundError("Product", product_id)

    def _validate_inventory(
        self,
        merged_items: dict[int, int],
        product_map: dict[int, Product],
    ) -> None:
        for product_id, quantity in merged_items.items():
            product = product_map[product_id]
            if quantity > product.quantity_in_stock:
                raise InsufficientStockError(
                    product_id=product_id,
                    available=product.quantity_in_stock,
                    requested=quantity,
                )

    def _calculate_total(
        self,
        merged_items: dict[int, int],
        product_map: dict[int, Product],
    ) -> Decimal:
        total = Decimal("0")
        for product_id, quantity in merged_items.items():
            product = product_map[product_id]
            total += product.price * quantity
        return total

    def _build_order_items(
        self,
        merged_items: dict[int, int],
        product_map: dict[int, Product],
    ) -> list[OrderItem]:
        return [
            OrderItem(
                product_id=product_id,
                quantity=quantity,
                price_at_purchase=product_map[product_id].price,
            )
            for product_id, quantity in merged_items.items()
        ]

    def _deduct_inventory(self, merged_items: dict[int, int]) -> None:
        for product_id, quantity in merged_items.items():
            decremented = self._products.decrement_stock(product_id, quantity)
            if not decremented:
                product = self._products.get_by_id(product_id)
                available = product.quantity_in_stock if product is not None else 0
                raise InsufficientStockError(
                    product_id=product_id,
                    available=available,
                    requested=quantity,
                )

    def _restore_inventory(self, items: list[OrderItem]) -> None:
        for item in items:
            restored = self._products.increment_stock(item.product_id, item.quantity)
            if not restored:
                raise NotFoundError("Product", item.product_id)
