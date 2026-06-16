from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_request_validation_error_returns_422(client: TestClient):
    response = client.post(
        "/products",
        json={
            "name": "Missing Fields",
        },
    )

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_list_orders_with_customer_filter(client, sample_product, sample_customer):
    client.post(
        "/orders",
        json={
            "customer_id": sample_customer.id,
            "items": [{"product_id": sample_product.id, "quantity": 1}],
        },
    )

    response = client.get("/orders", params={"customer_id": sample_customer.id})
    assert response.status_code == 200
    assert len(response.json()) == 1
