from __future__ import annotations

import pytest


@pytest.mark.integration
def test_create_customer(client):
    response = client.post(
        "/customers",
        json={
            "full_name": "API Customer",
            "email": "api.customer@example.com",
            "phone": "+15550001111",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "api.customer@example.com"


@pytest.mark.integration
def test_create_customer_duplicate_email_returns_409(client, sample_customer):
    response = client.post(
        "/customers",
        json={
            "full_name": "Duplicate",
            "email": sample_customer.email,
        },
    )

    assert response.status_code == 409
    assert response.json()["code"] == "DUPLICATE_EMAIL"


@pytest.mark.integration
def test_list_and_get_customer(client, sample_customer):
    list_response = client.get("/customers")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/customers/{sample_customer.id}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == sample_customer.id


@pytest.mark.integration
def test_get_customer_not_found(client):
    response = client.get("/customers/9999")
    assert response.status_code == 404


@pytest.mark.integration
def test_delete_customer(client, sample_customer):
    response = client.delete(f"/customers/{sample_customer.id}")
    assert response.status_code == 204
    assert client.get(f"/customers/{sample_customer.id}").status_code == 404


@pytest.mark.integration
def test_delete_customer_blocked_when_orders_exist(
    client,
    order_service,
    sample_customer,
    sample_product,
):
    from app.services.order_service import OrderItemInput

    order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )

    response = client.delete(f"/customers/{sample_customer.id}")
    assert response.status_code == 409
    assert response.json()["code"] == "DELETE_BLOCKED"
