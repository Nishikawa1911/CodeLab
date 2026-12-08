"""Тапсырма шешімдеріне (submissions) арналған репозиторий."""
import uuid

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.submission import Submission
from app.repositories.base import BaseRepository


class SubmissionRepository(BaseRepository[Submission]):
    def __init__(self, db: Session):
        super().__init__(Submission, db)

    def get_by_student(self, student_id: uuid.UUID, skip: int = 0, limit: int = 50) -> list[Submission]:
        stmt = (
            select(Submission)
            .where(Submission.student_id == student_id)
            .order_by(desc(Submission.submitted_at))
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(stmt).all())

    def get_by_student_and_task(self, student_id: uuid.UUID, task_id: uuid.UUID) -> list[Submission]:
        stmt = (
            select(Submission)
            .where(Submission.student_id == student_id, Submission.task_id == task_id)
            .order_by(desc(Submission.submitted_at))
        )
        return list(self.db.scalars(stmt).all())

    def get_best_final_for_task(self, student_id: uuid.UUID, task_id: uuid.UUID) -> Submission | None:
        """Тапсырма үшін студенттің ең жоғары ұпай алған финалды (is_final=True) шешімі."""
        stmt = (
            select(Submission)
            .where(
                Submission.student_id == student_id,
                Submission.task_id == task_id,
                Submission.is_final.is_(True),
            )
            .order_by(desc(Submission.score))
        )
        return self.db.scalars(stmt).first()

    def get_all_final_by_student(self, student_id: uuid.UUID) -> list[Submission]:
        stmt = select(Submission).where(
            Submission.student_id == student_id, Submission.is_final.is_(True)
        )
        return list(self.db.scalars(stmt).all())

    def get_all_final_by_student_and_task_ids(
        self, student_id: uuid.UUID, task_ids: list[uuid.UUID]
    ) -> list[Submission]:
        """Оқытушы кабинетіндегі бір студенттің белгілі бір курс тапсырмалары
        бойынша финалды шешімдерін алу (прогресс/ұпай есептеу үшін)."""
        if not task_ids:
            return []
        stmt = select(Submission).where(
            Submission.student_id == student_id,
            Submission.is_final.is_(True),
            Submission.task_id.in_(task_ids),
        )
        return list(self.db.scalars(stmt).all())
