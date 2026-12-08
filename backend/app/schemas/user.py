"""Пайдаланушыға қатысты Pydantic схемалары."""
import uuid
from datetime import datetime

from pydantic import EmailStr, Field

from app.models.enums import UserRole
from app.schemas.common import ORMBaseModel


class UserBase(ORMBaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr


class UserRead(UserBase):
    """API арқылы қайтарылатын қауіпсіз пайдаланушы профилі (құпия сөзсіз)."""

    id: uuid.UUID
    role: UserRole
    avatar_url: str | None = None
    bio: str | None = None
    student_group: str | None = None
    course_number: int | None = None
    is_active: bool
    created_at: datetime


class UserUpdate(ORMBaseModel):
    """Профильді өңдеу үшін — барлық өрістер міндетті емес (partial update)."""

    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    bio: str | None = Field(default=None, max_length=2000)
    avatar_url: str | None = None
    student_group: str | None = Field(default=None, max_length=50)
    course_number: int | None = Field(default=None, ge=1, le=6)


class UserRoleUpdate(ORMBaseModel):
    """Тек әкімшіге рұқсат етілген — пайдаланушы рөлін өзгерту."""

    role: UserRole
