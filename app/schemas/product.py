from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Widget A"])
    sku: str = Field(..., min_length=1, max_length=100, examples=["WDG-001"])
    price: Decimal = Field(..., ge=0, examples=["29.99"])
    quantity_in_stock: int = Field(..., ge=0, examples=[100])


class ProductUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Widget A"])
    sku: str = Field(..., min_length=1, max_length=100, examples=["WDG-001"])
    price: Decimal = Field(..., ge=0, examples=["29.99"])
    quantity_in_stock: int = Field(..., ge=0, examples=[100])


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sku: str
    price: Decimal
    quantity_in_stock: int
    created_at: datetime
