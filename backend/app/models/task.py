"""Тапсырма (coding task) және оның жасырын тесттерінің моделі."""
import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import TaskDifficulty
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class Task(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "tasks"

    lesson_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False)
    created_by_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    hint: Mapped[str | None] = mapped_column(Text, nullable=True)

    difficulty: Mapped[TaskDifficulty] = mapped_column(
        Enum(TaskDifficulty, name="task_difficulty"), default=TaskDifficulty.EASY, nullable=False
    )
    points: Mapped[int] = mapped_column(Integer, default=10)

    # Тілдер бойынша бастапқы код үлгісі: {"python": "...", "javascript": "...", ...}
    starter_code: Mapped[dict] = mapped_column(JSONB, default=dict)

    # --- Байланыстар ---
    lesson: Mapped["Lesson"] = relationship(back_populates="tasks")
    tests: Mapped[list["TaskTest"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )
    submissions: Mapped[list["Submission"]] = relationship(back_populates="task")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Task id={self.id} title={self.title!r}>"


class TaskTest(Base, UUIDPrimaryKeyMixin):
    """
    Тапсырманың тест мысалдары. is_hidden=True болса, студентке тек
    кіру/шығу көрсетілмейді — тек "өтті/өтпеді" нәтижесі ғана қайтарылады.
    """

    __tablename__ = "task_tests"

    task_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=False)

    input: Mapped[str] = mapped_column(Text, nullable=False)
    expected_output: Mapped[str] = mapped_column(Text, nullable=False)
    is_hidden: Mapped[bool] = mapped_column(default=False)

    task: Mapped["Task"] = relationship(back_populates="tests")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<TaskTest id={self.id} task_id={self.task_id}>"
