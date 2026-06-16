from __future__ import annotations

import pytest

from app.services.exceptions import DeleteBlockedError, DuplicateEmailError, NotFoundError
from app.services.order_service import OrderItemInput


def test_create_customer_success(customer_service, db_session):
    customer = customer_service.create(
        full_name="John Smith",
        email="john@example.com",
        phone="+15559876543",
    )
    db_session.commit()

    assert customer.id is not None
    assert customer.email == "john@example.com"


def test_create_customer_duplicate_email(customer_service, sample_customer):
    with pytest.raises(DuplicateEmailError) as exc_info:
        customer_service.create(
            full_name="Another Person",
            email=sample_customer.email,
        )

    assert exc_info.value.email == sample_customer.email


def test_get_customer_not_found(customer_service):
    with pytest.raises(NotFoundError):
        customer_service.get(9999)


def test_delete_customer_success(customer_service, sample_customer, db_session):
    customer_service.delete(sample_customer.id)
    db_session.commit()

    with pytest.raises(NotFoundError):
        customer_service.get(sample_customer.id)


def test_delete_customer_blocked_when_orders_exist(
    customer_service,
    order_service,
    sample_customer,
    sample_product,
):
    order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )

    with pytest.raises(DeleteBlockedError):
        customer_service.delete(sample_customer.id)


def test_list_customers(customer_service, sample_customer, db_session):
    customer_service.create(
        full_name="Second Customer",
        email="second@example.com",
    )
    db_session.commit()

    customers = customer_service.list()
    assert len(customers) == 2
