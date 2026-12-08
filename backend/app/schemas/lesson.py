"""Сабақ схемалары."""
import uuid
from datetime import datetime

from pydantic import Field

from app.models.enums import LessonStatus
from app.schemas.common import ORMBaseModel


class LessonBase(ORMBaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(default="", max_length=2000)
    theory_content: str = Field(default="", max_length=20000)
    order: int = Field(ge=1)
    duration_minutes: int = Field(default=30, ge=1, le=600)


class LessonCreate(LessonBase):
    course_id: uuid.UUID


class LessonUpdate(ORMBaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    theory_content: str | None = Field(default=None, max_length=20000)
    order: int | None = Field(default=None, ge=1)
    duration_minutes: int | None = Field(default=None, ge=1, le=600)


class LessonRead(LessonBase):
    id: uuid.UUID
    course_id: uuid.UUID
    tasks_count: int
    created_at: datetime


class LessonWithProgress(LessonRead):
    """Студентке арналған — сабақ статусы мен орындалған тапсырма саны қосылған."""

    status: LessonStatus = LessonStatus.LOCKED
    completed_tasks: int = 0
