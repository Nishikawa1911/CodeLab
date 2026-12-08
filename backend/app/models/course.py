"""Курс моделі."""
import uuid

from sqlalchemy import Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import CourseLevel, ProgrammingLanguage
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Course(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "courses"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    category: Mapped[str] = mapped_column(String(100), nullable=False, default="Жалпы")
    icon: Mapped[str] = mapped_column(String(16), default="📘")
    cover_color: Mapped[str] = mapped_column(String(64), default="from-brand-500 to-brand-600")

    level: Mapped[CourseLevel] = mapped_column(
        Enum(CourseLevel, name="course_level"), default=CourseLevel.BEGINNER, nullable=False
    )
    language: Mapped[ProgrammingLanguage] = mapped_column(
        Enum(ProgrammingLanguage, name="programming_language"), nullable=False
    )

    duration_weeks: Mapped[int] = mapped_column(Integer, default=8)
    rating: Mapped[float] = mapped_column(Float, default=0.0)

    teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # --- Байланыстар ---
    teacher: Mapped["User"] = relationship(back_populates="taught_courses")
    lessons: Mapped[list["Lesson"]] = relationship(
        back_populates="course", cascade="all, delete-orphan", order_by="Lesson.order"
    )
    enrollments: Mapped[list["Enrollment"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )

    @property
    def students_count(self) -> int:
        return len(self.enrollments)

    @property
    def total_lessons(self) -> int:
        return len(self.lessons)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Course id={self.id} title={self.title!r}>"
