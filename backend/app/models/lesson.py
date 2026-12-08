"""Сабақ (теориялық материал) моделі."""
import uuid

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Lesson(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "lessons"

    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    # Теориялық материал — Markdown форматында сақталады, Frontend оны рендерлейді
    theory_content: Mapped[str] = mapped_column(Text, default="")

    order: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30)

    # --- Байланыстар ---
    course: Mapped["Course"] = relationship(back_populates="lessons")
    tasks: Mapped[list["Task"]] = relationship(
        back_populates="lesson", cascade="all, delete-orphan", order_by="Task.created_at"
    )

    @property
    def tasks_count(self) -> int:
        return len(self.tasks)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Lesson id={self.id} title={self.title!r} order={self.order}>"
