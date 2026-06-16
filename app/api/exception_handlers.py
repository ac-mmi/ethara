from __future__ import annotations

import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.common import ErrorResponse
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

logger = logging.getLogger(__name__)


def _error_response(
    *,
    status_code: int,
    detail: str,
    code: str | None = None,
) -> JSONResponse:
    payload = ErrorResponse(detail=detail, code=code)
    return JSONResponse(status_code=status_code, content=payload.model_dump())


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
        logger.info("Resource not found: %s", exc)
        return _error_response(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
            code="NOT_FOUND",
        )

    @app.exception_handler(DuplicateSkuError)
    async def handle_duplicate_sku(_: Request, exc: DuplicateSkuError) -> JSONResponse:
        logger.info("Duplicate SKU rejected: %s", exc.sku)
        return _error_response(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
            code="DUPLICATE_SKU",
        )

    @app.exception_handler(DuplicateEmailError)
    async def handle_duplicate_email(_: Request, exc: DuplicateEmailError) -> JSONResponse:
        logger.info("Duplicate email rejected: %s", exc.email)
        return _error_response(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
            code="DUPLICATE_EMAIL",
        )

    @app.exception_handler(DeleteBlockedError)
    async def handle_delete_blocked(_: Request, exc: DeleteBlockedError) -> JSONResponse:
        logger.info("Delete blocked: %s", exc)
        return _error_response(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
            code="DELETE_BLOCKED",
        )

    @app.exception_handler(InsufficientStockError)
    async def handle_insufficient_stock(_: Request, exc: InsufficientStockError) -> JSONResponse:
        logger.info("Insufficient stock: %s", exc)
        return _error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
            code="INSUFFICIENT_STOCK",
        )

    async def handle_negative_value(_: Request, exc: DomainError) -> JSONResponse:
        logger.info("Validation error: %s", exc)
        return _error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
            code="INVALID_VALUE",
        )

    for negative_error in (
        NegativeInventoryError,
        NegativePriceError,
        NegativeQuantityError,
    ):
        app.add_exception_handler(negative_error, handle_negative_value)

    @app.exception_handler(DomainError)
    async def handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        logger.info("Domain error: %s", exc)
        return _error_response(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
            code="DOMAIN_ERROR",
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        logger.info("Request validation failed: %s", exc.errors())
        return _error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Request validation failed",
            code="VALIDATION_ERROR",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unexpected server error")
        return _error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
            code="INTERNAL_ERROR",
        )
