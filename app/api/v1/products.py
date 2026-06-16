from __future__ import annotations

import logging

from fastapi import APIRouter, Query, status

from app.api.deps import DbSession, ProductServiceDep
from app.schemas.common import ErrorResponse
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/products", tags=["Products"])


@router.post(
    "",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a product",
    responses={
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Duplicate SKU"},
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Invalid values"},
    },
)
def create_product(
    payload: ProductCreate,
    db: DbSession,
    service: ProductServiceDep,
) -> ProductRead:
    logger.info("Creating product with SKU=%s", payload.sku)
    product = service.create(**payload.model_dump())
    db.commit()
    return ProductRead.model_validate(product)


@router.get(
    "",
    response_model=list[ProductRead],
    summary="List products",
)
def list_products(
    service: ProductServiceDep,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
) -> list[ProductRead]:
    products = service.list(skip=skip, limit=limit)
    return [ProductRead.model_validate(product) for product in products]


@router.get(
    "/{product_id}",
    response_model=ProductRead,
    summary="Get a product by ID",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def get_product(product_id: int, service: ProductServiceDep) -> ProductRead:
    product = service.get(product_id)
    return ProductRead.model_validate(product)


@router.put(
    "/{product_id}",
    response_model=ProductRead,
    summary="Update a product",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Duplicate SKU"},
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse, "description": "Invalid values"},
    },
)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: DbSession,
    service: ProductServiceDep,
) -> ProductRead:
    logger.info("Updating product id=%s", product_id)
    product = service.update(product_id, **payload.model_dump())
    db.commit()
    return ProductRead.model_validate(product)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a product",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Product is referenced"},
    },
)
def delete_product(product_id: int, db: DbSession, service: ProductServiceDep) -> None:
    logger.info("Deleting product id=%s", product_id)
    service.delete(product_id)
    db.commit()
