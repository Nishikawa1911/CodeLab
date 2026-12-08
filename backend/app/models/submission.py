"""Студенттің тапсырма шешімі (submission) моделі."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ProgrammingLanguage, SubmissionStatus
from app.models.mixins import UUIDPrimaryKeyMixin


class Submission(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "submissions"

    task_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    language: Mapped[ProgrammingLanguage] = mapped_column(
        Enum(ProgrammingLanguage, name="submission_language"), nullable=False
    )
    code: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[SubmissionStatus] = mapped_column(
        Enum(SubmissionStatus, name="submission_status"), default=SubmissionStatus.PENDING, nullable=False
    )

    console_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Әр тесттің нәтижесі: [{"test_id": "...", "passed": true, "actual_output": "..."}]
    test_results: Mapped[list] = mapped_column(JSONB, default=list)

    score: Mapped[int] = mapped_column(Integer, default=0)
    is_final: Mapped[bool] = mapped_column(default=False)  # "Орындау" (False) vs "Тапсыру" (True)

    # Кодты орындауға кеткен уақыт (миллисекундпен). Sandbox executor өлшейді.
    execution_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # --- Оқытушының қолмен бағалауы (автоматты бағалаудан тәуелсіз, үстінен) ---
    teacher_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    graded_by_teacher: Mapped[bool] = mapped_column(default=False)

    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # --- Байланыстар ---
    task: Mapped["Task"] = relationship(back_populates="submissions")
    student: Mapped["User"] = relationship(back_populates="submissions")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Submission id={self.id} task={self.task_id} status={self.status}>"
