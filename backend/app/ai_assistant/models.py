"""AI көмекшісімен болған әр сұраныс/жауапты сақтайтын кесте.

Екі мақсатқа қызмет етеді:
1) Тарих — студент алдыңғы AI жауаптарын кейін қарай алады (болашақ UI үшін).
2) Rate limiting — пайдаланушының соңғы 1 сағатта жасаған сұраныстар санын осы
   кестеден санап, лимиттен асып кетуін болдырмаймыз (app/ai_assistant/rate_limiter.py).
"""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import UUIDPrimaryKeyMixin


class AIInteraction(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "ai_interactions"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    task_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=True, index=True
    )

    mode: Mapped[str] = mapped_column(String(32), nullable=False)
    language: Mapped[str | None] = mapped_column(String(32), nullable=True)

    # Сұраныстың өзі (студенттің сұрағы/коды) — тарих пен аудит үшін қысқартылып сақталады
    question: Mapped[str | None] = mapped_column(Text, nullable=True)
    code_snapshot: Mapped[str | None] = mapped_column(Text, nullable=True)

    answer: Mapped[str] = mapped_column(Text, nullable=False)
    is_mock: Mapped[bool] = mapped_column(default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

    # --- Байланыстар (бір бағытты — User/Task модельдерін өзгертпейміз) ---
    user: Mapped["User"] = relationship()  # noqa: F821
    task: Mapped["Task | None"] = relationship()  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover
        return f"<AIInteraction id={self.id} user={self.user_id} mode={self.mode}>"
