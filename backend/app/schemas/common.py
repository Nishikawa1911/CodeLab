"""Жалпы (barлық модульдерде қайта қолданылатын) Pydantic схемалары."""
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ORMBaseModel(BaseModel):
    """Барлық response схемалары осыдан мұрагерленеді — SQLAlchemy объектілерін оқи алады."""

    model_config = ConfigDict(from_attributes=True)


class SuccessResponse(BaseModel, Generic[T]):
    """Барлық сәтті жауаптар үшін бірыңғай конверт (envelope)."""

    success: bool = True
    data: T


class MessageResponse(BaseModel):
    success: bool = True
    message: str


class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    data: list[T]
    total: int
    page: int
    page_size: int
