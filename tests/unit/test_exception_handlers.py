from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.exception_handlers import register_exception_handlers
from app.services.exceptions import (
    DeleteBlockedError,
    DomainError,
    DuplicateEmailError,
    DuplicateSkuError,
    InsufficientStockError,
    NegativeInventoryError,
    NegativePriceError,
    NegativeQuantityError,
    NotFoundError,
)


def _build_test_app() -> FastAPI:
    test_app = FastAPI()
    register_exception_handlers(test_app)

    @test_app.get("/not-found")
    def not_found() -> None:
        raise NotFoundError("Product", 1)

    @test_app.get("/duplicate-sku")
    def duplicate_sku() -> None:
        raise DuplicateSkuError("SKU-1")

    @test_app.get("/duplicate-email")
    def duplicate_email() -> None:
        raise DuplicateEmailError("a@example.com")

    @test_app.get("/delete-blocked")
    def delete_blocked() -> None:
        raise DeleteBlockedError("Product", "referenced")

    @test_app.get("/insufficient-stock")
    def insufficient_stock() -> None:
        raise InsufficientStockError(product_id=1, available=2, requested=5)

    @test_app.get("/negative-inventory")
    def negative_inventory() -> None:
        raise NegativeInventoryError(-1)

    @test_app.get("/negative-price")
    def negative_price() -> None:
        raise NegativePriceError("-1")

    @test_app.get("/negative-quantity")
    def negative_quantity() -> None:
        raise NegativeQuantityError(0)

    @test_app.get("/domain-error")
    def domain_error() -> None:
        raise DomainError("generic domain failure")

    @test_app.get("/unexpected")
    def unexpected() -> None:
        raise RuntimeError("boom")

    return test_app


def test_exception_handlers_map_domain_errors_to_status_codes():
    client = TestClient(_build_test_app(), raise_server_exceptions=False)

    assert client.get("/not-found").status_code == 404
    assert client.get("/duplicate-sku").status_code == 409
    assert client.get("/duplicate-email").status_code == 409
    assert client.get("/delete-blocked").status_code == 409
    assert client.get("/insufficient-stock").status_code == 422
    assert client.get("/negative-inventory").status_code == 400
    assert client.get("/negative-price").status_code == 400
    assert client.get("/negative-quantity").status_code == 400
    assert client.get("/domain-error").status_code == 400
    assert client.get("/unexpected").status_code == 500


def test_exception_handlers_include_error_codes():
    client = TestClient(_build_test_app(), raise_server_exceptions=False)

    response = client.get("/duplicate-sku")
    body = response.json()
    assert body["code"] == "DUPLICATE_SKU"
    assert "SKU-1" in body["detail"]
