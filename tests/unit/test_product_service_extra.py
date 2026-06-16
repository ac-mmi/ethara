from __future__ import annotations

from decimal import Decimal

import pytest

from app.services.exceptions import NotFoundError
from app.services.order_service import OrderItemInput


def test_update_product_not_found(product_service):
    with pytest.raises(NotFoundError):
        product_service.update(
            9999,
            name="Missing",
            sku="MISSING",
            price=Decimal("1.00"),
            quantity_in_stock=0,
        )


def test_delete_product_returns_not_found_when_row_missing(
    product_service,
    sample_product,
):
    product_service.delete(sample_product.id)

    with pytest.raises(NotFoundError):
        product_service.delete(sample_product.id)


def test_get_by_ids_for_update_empty_list(product_service, db_session):
    products = product_service._products.get_by_ids_for_update([])
    assert products == []
