from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker


@pytest.mark.integration
def test_create_order_deducts_stock(client, sample_product, sample_customer):
    response = client.post(
        "/orders",
        json={
            "customer_id": sample_customer.id,
            "items": [{"product_id": sample_product.id, "quantity": 3}],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["total_amount"] == "75.00"
    assert len(body["items"]) == 1
    assert body["customer"]["id"] == sample_customer.id

    product_response = client.get(f"/products/{sample_product.id}")
    assert product_response.json()["quantity_in_stock"] == 97


@pytest.mark.integration
def test_create_order_insufficient_stock_returns_422(
    client,
    sample_product,
    sample_customer,
):
    response = client.post(
        "/orders",
        json={
            "customer_id": sample_customer.id,
            "items": [{"product_id": sample_product.id, "quantity": 500}],
        },
    )

    assert response.status_code == 422
    assert response.json()["code"] == "INSUFFICIENT_STOCK"

    product_response = client.get(f"/products/{sample_product.id}")
    assert product_response.json()["quantity_in_stock"] == 100


@pytest.mark.integration
def test_list_and_get_order(client, sample_product, sample_customer):
    create_response = client.post(
        "/orders",
        json={
            "customer_id": sample_customer.id,
            "items": [{"product_id": sample_product.id, "quantity": 1}],
        },
    )
    order_id = create_response.json()["id"]

    list_response = client.get("/orders")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    detail_response = client.get(f"/orders/{order_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == order_id
    assert len(detail_response.json()["items"]) == 1


@pytest.mark.integration
def test_delete_order_restores_stock(client, sample_product, sample_customer):
    create_response = client.post(
        "/orders",
        json={
            "customer_id": sample_customer.id,
            "items": [{"product_id": sample_product.id, "quantity": 6}],
        },
    )
    order_id = create_response.json()["id"]

    delete_response = client.delete(f"/orders/{order_id}")
    assert delete_response.status_code == 204

    product_response = client.get(f"/products/{sample_product.id}")
    assert product_response.json()["quantity_in_stock"] == 100
    assert client.get(f"/orders/{order_id}").status_code == 404


@pytest.mark.integration
def test_get_order_not_found(client):
    response = client.get("/orders/9999")
    assert response.status_code == 404


@pytest.mark.integration
def test_create_order_validation_error(client, sample_customer):
    response = client.post(
        "/orders",
        json={
            "customer_id": sample_customer.id,
            "items": [],
        },
    )

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


@pytest.mark.integration
def test_concurrent_orders_via_api(
    engine,
    sample_customer,
    low_stock_product,
    requires_postgresql,
):
    barrier = threading.Barrier(2)
    results: list[int] = []

    def place_order(test_client: TestClient) -> None:
        barrier.wait(timeout=5)
        response = test_client.post(
            "/orders",
            json={
                "customer_id": sample_customer.id,
                "items": [{"product_id": low_stock_product.id, "quantity": 8}],
            },
        )
        results.append(response.status_code)

    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    clients: list[TestClient] = []

    def override_get_db():
        session = session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    from app.api.deps import get_db
    from app.main import app

    app.dependency_overrides[get_db] = override_get_db
    try:
        clients = [TestClient(app) for _ in range(2)]
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(place_order, clients[index]) for index in range(2)]
            for future in futures:
                future.result()
    finally:
        app.dependency_overrides.clear()
        for test_client in clients:
            test_client.close()

    assert 201 in results
    assert 422 in results

    product_response = clients[0].get(f"/products/{low_stock_product.id}")
    assert product_response.json()["quantity_in_stock"] == 2


@pytest.mark.integration
def test_create_order_customer_not_found(client, sample_product):
    response = client.post(
        "/orders",
        json={
            "customer_id": 9999,
            "items": [{"product_id": sample_product.id, "quantity": 1}],
        },
    )

    assert response.status_code == 404
