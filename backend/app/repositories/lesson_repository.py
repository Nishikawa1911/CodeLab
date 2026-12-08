"""Сабақтарға арналған репозиторий."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.lesson import Lesson
from app.repositories.base import BaseRepository


class LessonRepository(BaseRepository[Lesson]):
    def __init__(self, db: Session):
        super().__init__(Lesson, db)

    def get_by_course(self, course_id: uuid.UUID) -> list[Lesson]:
        stmt = (
            select(Lesson)
            .where(Lesson.course_id == course_id)
            .options(joinedload(Lesson.tasks))
            .order_by(Lesson.order)
        )
        return list(self.db.scalars(stmt).unique().all())

    def get_by_id_detailed(self, lesson_id: uuid.UUID) -> Lesson | None:
        stmt = select(Lesson).where(Lesson.id == lesson_id).options(joinedload(Lesson.tasks))
        return self.db.scalars(stmt).unique().first()
