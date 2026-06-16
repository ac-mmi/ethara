from __future__ import annotations

from decimal import Decimal

import pytest

from app.services.exceptions import (
    DeleteBlockedError,
    DuplicateSkuError,
    NegativeInventoryError,
    NegativePriceError,
    NotFoundError,
)
from app.services.order_service import OrderItemInput, OrderService


def test_create_product_success(product_service, db_session):
    product = product_service.create(
        name="Gadget",
        sku="GAD-001",
        price=Decimal("19.99"),
        quantity_in_stock=50,
    )
    db_session.commit()

    assert product.id is not None
    assert product.sku == "GAD-001"
    assert product.quantity_in_stock == 50


def test_create_product_duplicate_sku(product_service, sample_product, db_session):
    with pytest.raises(DuplicateSkuError) as exc_info:
        product_service.create(
            name="Duplicate",
            sku=sample_product.sku,
            price=Decimal("5.00"),
            quantity_in_stock=1,
        )

    assert exc_info.value.sku == sample_product.sku
    db_session.rollback()


def test_update_product_duplicate_sku(product_service, sample_product, db_session):
    other = product_service.create(
        name="Other",
        sku="OTHER-001",
        price=Decimal("5.00"),
        quantity_in_stock=1,
    )
    db_session.commit()

    with pytest.raises(DuplicateSkuError):
        product_service.update(
            other.id,
            name="Other",
            sku=sample_product.sku,
            price=Decimal("5.00"),
            quantity_in_stock=1,
        )


def test_create_product_negative_inventory(product_service):
    with pytest.raises(NegativeInventoryError):
        product_service.create(
            name="Bad Stock",
            sku="BAD-STOCK",
            price=Decimal("1.00"),
            quantity_in_stock=-1,
        )


def test_create_product_negative_price(product_service):
    with pytest.raises(NegativePriceError):
        product_service.create(
            name="Bad Price",
            sku="BAD-PRICE",
            price=Decimal("-1.00"),
            quantity_in_stock=1,
        )


def test_get_product_not_found(product_service):
    with pytest.raises(NotFoundError):
        product_service.get(9999)


def test_update_product_success(product_service, sample_product, db_session):
    updated = product_service.update(
        sample_product.id,
        name="Updated Widget",
        sku=sample_product.sku,
        price=Decimal("30.00"),
        quantity_in_stock=75,
    )
    db_session.commit()

    assert updated.name == "Updated Widget"
    assert updated.price == Decimal("30.00")
    assert updated.quantity_in_stock == 75


def test_delete_product_success(product_service, sample_product, db_session):
    product_service.delete(sample_product.id)
    db_session.commit()

    with pytest.raises(NotFoundError):
        product_service.get(sample_product.id)


def test_delete_product_blocked_when_referenced(
    product_service,
    order_service,
    sample_product,
    sample_customer,
    db_session,
):
    order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )

    with pytest.raises(DeleteBlockedError):
        product_service.delete(sample_product.id)


def test_list_products(product_service, sample_product, db_session):
    product_service.create(
        name="Second",
        sku="WDG-002",
        price=Decimal("15.00"),
        quantity_in_stock=20,
    )
    db_session.commit()

    products = product_service.list()
    assert len(products) == 2
