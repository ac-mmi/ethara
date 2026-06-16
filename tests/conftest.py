from __future__ import annotations

import os
from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import BigInteger, Integer, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.db.base import Base
from app.main import app
from app.models.customer import Customer
from app.models.product import Product
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.product_service import ProductService

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/inventory_test",
)

TABLES = ("order_items", "orders", "products", "customers")


def _clean_tables(engine: Engine) -> None:
    with engine.begin() as connection:
        if engine.dialect.name == "postgresql":
            connection.execute(
                text(f"TRUNCATE TABLE {', '.join(TABLES)} RESTART IDENTITY CASCADE")
            )
            return

        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())


def _configure_sqlite_metadata() -> None:
    for table in Base.metadata.tables.values():
        for column in table.columns:
            if column.primary_key and isinstance(column.type, BigInteger):
                column.type = Integer()


def _create_engine() -> Engine:
    if os.getenv("USE_SQLITE", "").lower() in {"1", "true", "yes"}:
        _configure_sqlite_metadata()
        return create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

    postgres_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    try:
        with postgres_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return postgres_engine
    except Exception:
        postgres_engine.dispose()
        _configure_sqlite_metadata()
        return create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )


@pytest.fixture(scope="session")
def engine() -> Generator[Engine, None, None]:
    test_engine = _create_engine()
    Base.metadata.create_all(test_engine)
    yield test_engine
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


@pytest.fixture(scope="session")
def uses_postgresql(engine: Engine) -> bool:
    return engine.dialect.name == "postgresql"


@pytest.fixture
def requires_postgresql(uses_postgresql: bool) -> None:
    if not uses_postgresql:
        pytest.skip("Requires PostgreSQL")


@pytest.fixture(autouse=True)
def clean_database(engine: Engine) -> Generator[None, None, None]:
    _clean_tables(engine)
    yield
    _clean_tables(engine)


@pytest.fixture
def db_session(engine: Engine) -> Generator[Session, None, None]:
    session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def product_service(db_session: Session) -> ProductService:
    return ProductService(db_session, ProductRepository(db_session))


@pytest.fixture
def customer_service(db_session: Session) -> CustomerService:
    return CustomerService(CustomerRepository(db_session))


@pytest.fixture
def order_service(db_session: Session) -> OrderService:
    return OrderService(
        db_session,
        OrderRepository(db_session),
        ProductRepository(db_session),
        CustomerRepository(db_session),
    )


def build_order_service(session: Session) -> OrderService:
    return OrderService(
        session,
        OrderRepository(session),
        ProductRepository(session),
        CustomerRepository(session),
    )


@pytest.fixture
def sample_product(product_service: ProductService, db_session: Session) -> Product:
    product = product_service.create(
        name="Widget",
        sku="WDG-001",
        price=Decimal("25.00"),
        quantity_in_stock=100,
    )
    db_session.commit()
    db_session.refresh(product)
    return product


@pytest.fixture
def low_stock_product(product_service: ProductService, db_session: Session) -> Product:
    product = product_service.create(
        name="Limited Widget",
        sku="WDG-LIMITED",
        price=Decimal("10.00"),
        quantity_in_stock=10,
    )
    db_session.commit()
    db_session.refresh(product)
    return product


@pytest.fixture
def sample_customer(customer_service: CustomerService, db_session: Session) -> Customer:
    customer = customer_service.create(
        full_name="Jane Doe",
        email="jane@example.com",
        phone="+15551234567",
    )
    db_session.commit()
    db_session.refresh(customer)
    return customer


@pytest.fixture
def client(engine: Engine) -> Generator[TestClient, None, None]:
    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    def override_get_db() -> Generator[Session, None, None]:
        session = session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()
