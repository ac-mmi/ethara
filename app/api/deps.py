from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, get_engine
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.product_service import ProductService


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal(bind=get_engine())
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_product_repository(
    db: Annotated[Session, Depends(get_db)],
) -> ProductRepository:
    return ProductRepository(db)


def get_customer_repository(
    db: Annotated[Session, Depends(get_db)],
) -> CustomerRepository:
    return CustomerRepository(db)


def get_order_repository(
    db: Annotated[Session, Depends(get_db)],
) -> OrderRepository:
    return OrderRepository(db)


def get_product_service(
    db: Annotated[Session, Depends(get_db)],
    product_repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> ProductService:
    return ProductService(db, product_repository)


def get_customer_service(
    customer_repository: Annotated[CustomerRepository, Depends(get_customer_repository)],
) -> CustomerService:
    return CustomerService(customer_repository)


def get_order_service(
    db: Annotated[Session, Depends(get_db)],
    order_repository: Annotated[OrderRepository, Depends(get_order_repository)],
    product_repository: Annotated[ProductRepository, Depends(get_product_repository)],
    customer_repository: Annotated[CustomerRepository, Depends(get_customer_repository)],
) -> OrderService:
    return OrderService(db, order_repository, product_repository, customer_repository)


DbSession = Annotated[Session, Depends(get_db)]
ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
CustomerServiceDep = Annotated[CustomerService, Depends(get_customer_service)]
OrderServiceDep = Annotated[OrderService, Depends(get_order_service)]
