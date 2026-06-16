from __future__ import annotations

import logging

from fastapi import APIRouter, Query, status

from app.api.deps import CustomerServiceDep, DbSession
from app.schemas.common import ErrorResponse
from app.schemas.customer import CustomerCreate, CustomerRead

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post(
    "",
    response_model=CustomerRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a customer",
    responses={status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Duplicate email"}},
)
def create_customer(
    payload: CustomerCreate,
    db: DbSession,
    service: CustomerServiceDep,
) -> CustomerRead:
    logger.info("Creating customer with email=%s", payload.email)
    customer = service.create(**payload.model_dump())
    db.commit()
    return CustomerRead.model_validate(customer)


@router.get(
    "",
    response_model=list[CustomerRead],
    summary="List customers",
)
def list_customers(
    service: CustomerServiceDep,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
) -> list[CustomerRead]:
    customers = service.list(skip=skip, limit=limit)
    return [CustomerRead.model_validate(customer) for customer in customers]


@router.get(
    "/{customer_id}",
    response_model=CustomerRead,
    summary="Get a customer by ID",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def get_customer(customer_id: int, service: CustomerServiceDep) -> CustomerRead:
    customer = service.get(customer_id)
    return CustomerRead.model_validate(customer)


@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_409_CONFLICT: {"model": ErrorResponse, "description": "Customer has orders"},
    },
)
def delete_customer(customer_id: int, db: DbSession, service: CustomerServiceDep) -> None:
    logger.info("Deleting customer id=%s", customer_id)
    service.delete(customer_id)
    db.commit()
