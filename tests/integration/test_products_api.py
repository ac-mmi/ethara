from __future__ import annotations

import pytest


@pytest.mark.integration
def test_create_product(client):
    response = client.post(
        "/products",
        json={
            "name": "API Widget",
            "sku": "API-001",
            "price": "12.50",
            "quantity_in_stock": 25,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["sku"] == "API-001"
    assert body["quantity_in_stock"] == 25


@pytest.mark.integration
def test_create_product_duplicate_sku_returns_409(client, sample_product):
    response = client.post(
        "/products",
        json={
            "name": "Duplicate",
            "sku": sample_product.sku,
            "price": "1.00",
            "quantity_in_stock": 1,
        },
    )

    assert response.status_code == 409
    assert response.json()["code"] == "DUPLICATE_SKU"


@pytest.mark.integration
def test_create_product_negative_inventory_returns_400(client):
    response = client.post(
        "/products",
        json={
            "name": "Bad",
            "sku": "BAD-INV",
            "price": "1.00",
            "quantity_in_stock": -5,
        },
    )

    assert response.status_code == 422


@pytest.mark.integration
def test_list_and_get_product(client, sample_product):
    list_response = client.get("/products")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/products/{sample_product.id}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == sample_product.id


@pytest.mark.integration
def test_get_product_not_found(client):
    response = client.get("/products/9999")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


@pytest.mark.integration
def test_update_product(client, sample_product):
    response = client.put(
        f"/products/{sample_product.id}",
        json={
            "name": "Updated",
            "sku": sample_product.sku,
            "price": "99.99",
            "quantity_in_stock": 10,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated"
    assert response.json()["price"] == "99.99"


@pytest.mark.integration
def test_delete_product(client, sample_product):
    response = client.delete(f"/products/{sample_product.id}")
    assert response.status_code == 204
    assert client.get(f"/products/{sample_product.id}").status_code == 404


@pytest.mark.integration
def test_update_product_duplicate_sku_returns_409(client, sample_product):
    other = client.post(
        "/products",
        json={
            "name": "Other",
            "sku": "OTHER-SKU",
            "price": "5.00",
            "quantity_in_stock": 1,
        },
    )
    other_id = other.json()["id"]

    response = client.put(
        f"/products/{other_id}",
        json={
            "name": "Other",
            "sku": sample_product.sku,
            "price": "5.00",
            "quantity_in_stock": 1,
        },
    )

    assert response.status_code == 409
    assert response.json()["code"] == "DUPLICATE_SKU"


@pytest.mark.integration
def test_delete_product_blocked_when_referenced(
    client,
    order_service,
    sample_product,
    sample_customer,
):
    from app.services.order_service import OrderItemInput

    order_service.create_order(
        sample_customer.id,
        [OrderItemInput(product_id=sample_product.id, quantity=1)],
    )

    response = client.delete(f"/products/{sample_product.id}")
    assert response.status_code == 409
    assert response.json()["code"] == "DELETE_BLOCKED"
