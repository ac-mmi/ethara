from __future__ import annotations

import pytest

from app.services.exceptions import NotFoundError
from app.services.order_service import OrderItemInput


def test_delete_order_returns_not_found_when_already_deleted(
    order_service,
    sample_product,
    sample_customer,
):
    order = order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )

    order_service.delete_order(order.id)

    with pytest.raises(NotFoundError):
        order_service.delete_order(order.id)


def test_get_items_for_order(order_service, sample_product, sample_customer):
    order = order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=2)],
    )

    items = order_service.get_items(order.id)
    assert len(items) == 1
    assert items[0].quantity == 2
