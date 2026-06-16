from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from sqlalchemy.orm import sessionmaker

from app.services.exceptions import (
    DomainError,
    InsufficientStockError,
    NegativeQuantityError,
    NotFoundError,
)
from app.services.order_service import OrderItemInput
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from tests.conftest import build_order_service


def test_create_order_success_deducts_stock_and_calculates_total(
    order_service,
    product_service,
    sample_product,
    sample_customer,
):
    order = order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=2)],
    )

    assert order.id is not None
    assert order.total_amount == Decimal("50.00")

    refreshed_product = product_service.get(sample_product.id)
    assert refreshed_product.quantity_in_stock == 98


def test_create_order_insufficient_stock(
    order_service,
    sample_product,
    sample_customer,
):
    with pytest.raises(InsufficientStockError) as exc_info:
        order_service.create_order(
            sample_customer.id,
            [OrderItemInput(product_id=sample_product.id, quantity=150)],
        )

    assert exc_info.value.product_id == sample_product.id
    assert exc_info.value.available == 100
    assert exc_info.value.requested == 150


def test_create_order_rollback_on_insufficient_stock(
    order_service,
    product_service,
    sample_product,
    sample_customer,
):
    with pytest.raises(InsufficientStockError):
        order_service.create_order(
            sample_customer.id,
            [OrderItemInput(product_id=sample_product.id, quantity=150)],
        )

    assert order_service.list() == []
    assert product_service.get(sample_product.id).quantity_in_stock == 100


def test_create_order_empty_items_raises(order_service, sample_customer):
    with pytest.raises(DomainError, match="at least one item"):
        order_service.create_order(sample_customer.id, [])


def test_create_order_negative_quantity(order_service, sample_product, sample_customer):
    with pytest.raises(NegativeQuantityError):
        order_service.create_order(
            sample_customer.id,
            [OrderItemInput(product_id=sample_product.id, quantity=0)],
        )


def test_create_order_customer_not_found(order_service, sample_product):
    with pytest.raises(NotFoundError):
        order_service.create_order(
            9999,
            [OrderItemInput(product_id=sample_product.id, quantity=1)],
        )


def test_create_order_product_not_found(order_service, sample_customer):
    with pytest.raises(NotFoundError):
        order_service.create_order(
            sample_customer.id,
            [OrderItemInput(product_id=9999, quantity=1)],
        )


def test_create_order_merges_duplicate_product_lines(
    order_service,
    sample_product,
    sample_customer,
):
    order = order_service.create_order(
        sample_customer.id,
        [
            OrderItemInput(product_id=sample_product.id, quantity=2),
            OrderItemInput(product_id=sample_product.id, quantity=3),
        ],
    )

    assert order.total_amount == Decimal("125.00")
    items = order_service.get_items(order.id)
    assert len(items) == 1
    assert items[0].quantity == 5


def test_delete_order_restores_stock(
    order_service,
    product_service,
    sample_product,
    sample_customer,
):
    order = order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=4)],
    )
    assert product_service.get(sample_product.id).quantity_in_stock == 96

    order_service.delete_order(order.id)

    assert product_service.get(sample_product.id).quantity_in_stock == 100
    with pytest.raises(NotFoundError):
        order_service.get(order.id)


def test_delete_order_not_found(order_service):
    with pytest.raises(NotFoundError):
        order_service.delete_order(9999)


def test_concurrent_orders_only_one_succeeds(
    engine,
    sample_customer,
    low_stock_product,
    requires_postgresql,
):
    barrier = threading.Barrier(2)
    results: list[str] = []
    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    def place_order() -> None:
        session = session_factory()
        service = build_order_service(session)
        try:
            barrier.wait(timeout=5)
            service.create_order(
                sample_customer.id,
                [OrderItemInput(product_id=low_stock_product.id, quantity=8)],
            )
            results.append("success")
        except InsufficientStockError:
            session.rollback()
            results.append("insufficient")
        except Exception:
            session.rollback()
            results.append("error")
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(place_order) for _ in range(2)]
        for future in futures:
            future.result()

    assert results.count("success") == 1
    assert results.count("insufficient") == 1

    verify_session = session_factory()
    try:
        product = ProductRepository(verify_session).get_by_id(low_stock_product.id)
        orders = OrderRepository(verify_session).list()
        assert product is not None
        assert product.quantity_in_stock == 2
        assert len(orders) == 1
    finally:
        verify_session.close()


def test_get_order_not_found(order_service):
    with pytest.raises(NotFoundError):
        order_service.get(9999)


def test_list_orders_with_customer_filter(
    order_service,
    customer_service,
    db_session,
    sample_product,
    sample_customer,
):
    second_customer = customer_service.create(
        full_name="Second",
        email="second@example.com",
    )
    db_session.commit()

    order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )
    order_service.create_order(
        second_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )

    customer_orders = order_service.list(customer_id=sample_customer.id)
    assert len(customer_orders) == 1
    assert customer_orders[0].customer_id == sample_customer.id
