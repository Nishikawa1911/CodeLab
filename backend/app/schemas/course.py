"""Курс схемалары."""
import uuid
from datetime import datetime

from pydantic import Field

from app.models.enums import CourseLevel, ProgrammingLanguage
from app.schemas.common import ORMBaseModel
from app.schemas.user import UserRead


class CourseBase(ORMBaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(default="", max_length=4000)
    category: str = Field(default="Жалпы", max_length=100)
    icon: str = Field(default="📘", max_length=16)
    cover_color: str = Field(default="from-brand-500 to-brand-600", max_length=64)
    level: CourseLevel = CourseLevel.BEGINNER
    language: ProgrammingLanguage
    duration_weeks: int = Field(default=8, ge=1, le=52)


class CourseCreate(CourseBase):
    """Оқытушы/әкімші жаңа курс құру үшін қолданады."""

    pass


class CourseUpdate(ORMBaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, max_length=4000)
    category: str | None = Field(default=None, max_length=100)
    icon: str | None = Field(default=None, max_length=16)
    cover_color: str | None = Field(default=None, max_length=64)
    level: CourseLevel | None = None
    duration_weeks: int | None = Field(default=None, ge=1, le=52)


class CourseRead(CourseBase):
    id: uuid.UUID
    rating: float
    teacher: UserRead
    total_lessons: int
    students_count: int
    created_at: datetime


class CourseWithProgress(CourseRead):
    """Студентке арналған нұсқа — курстың жеке прогресі қосылған."""

    completed_lessons: int = 0
    is_enrolled: bool = False


class EnrollmentRead(ORMBaseModel):
    id: uuid.UUID
    student_id: uuid.UUID
    course_id: uuid.UUID
    enrolled_at: datetime
