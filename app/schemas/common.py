from __future__ import annotations

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    detail: str = Field(..., examples=["Resource not found"])
    code: str | None = Field(default=None, examples=["NOT_FOUND"])


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
