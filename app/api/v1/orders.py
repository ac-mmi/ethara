from __future__ import annotations

import logging

from fastapi import APIRouter, Query, status

from app.api.deps import CustomerServiceDep, OrderServiceDep
from app.schemas.common import ErrorResponse
from app.schemas.customer import CustomerRead
from app.schemas.order import OrderCreate, OrderDetail, OrderItemRead, OrderListItem
from app.services.order_service import OrderItemInput

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "",
    response_model=OrderDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Create an order",
    responses={
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "model": ErrorResponse,
            "description": "Insufficient stock or validation error",
        },
        status.HTTP_400_BAD_REQUEST: {"model": ErrorResponse},
    },
)
def create_order(payload: OrderCreate, service: OrderServiceDep, customer_service: CustomerServiceDep) -> OrderDetail:
    logger.info("Creating order for customer_id=%s", payload.customer_id)
    items = [
        OrderItemInput(product_id=item.product_id, quantity=item.quantity)
        for item in payload.items
    ]
    order = service.create_order(payload.customer_id, items)
    order_items = service.get_items(order.id)
    customer = customer_service.get(order.customer_id)

    return OrderDetail(
        id=order.id,
        customer_id=order.customer_id,
        total_amount=order.total_amount,
        created_at=order.created_at,
        items=[OrderItemRead.model_validate(item) for item in order_items],
        customer=CustomerRead.model_validate(customer),
    )


@router.get(
    "",
    response_model=list[OrderListItem],
    summary="List orders",
)
def list_orders(
    service: OrderServiceDep,
    customer_id: int | None = Query(default=None, gt=0, description="Filter by customer ID"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
) -> list[OrderListItem]:
    orders = service.list(customer_id=customer_id, skip=skip, limit=limit)
    return [OrderListItem.model_validate(order) for order in orders]


@router.get(
    "/{order_id}",
    response_model=OrderDetail,
    summary="Get an order by ID",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def get_order(
    order_id: int,
    service: OrderServiceDep,
    customer_service: CustomerServiceDep,
) -> OrderDetail:
    order = service.get(order_id)
    order_items = service.get_items(order_id)
    customer = customer_service.get(order.customer_id)

    return OrderDetail(
        id=order.id,
        customer_id=order.customer_id,
        total_amount=order.total_amount,
        created_at=order.created_at,
        items=[OrderItemRead.model_validate(item) for item in order_items],
        customer=CustomerRead.model_validate(customer),
    )


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an order",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def delete_order(order_id: int, service: OrderServiceDep) -> None:
    logger.info("Deleting order id=%s", order_id)
    service.delete_order(order_id)
