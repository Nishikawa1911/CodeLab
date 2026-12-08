"""Тапсырмалар мен тесттерге арналған репозиторий."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.task import Task, TaskTest
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    def __init__(self, db: Session):
        super().__init__(Task, db)

    def get_by_lesson(self, lesson_id: uuid.UUID) -> list[Task]:
        stmt = select(Task).where(Task.lesson_id == lesson_id).options(joinedload(Task.tests))
        return list(self.db.scalars(stmt).unique().all())

    def get_by_id_detailed(self, task_id: uuid.UUID) -> Task | None:
        stmt = select(Task).where(Task.id == task_id).options(joinedload(Task.tests), joinedload(Task.lesson))
        return self.db.scalars(stmt).unique().first()

    def add_tests(self, task: Task, tests_data: list[dict]) -> None:
        for test_data in tests_data:
            self.db.add(TaskTest(task_id=task.id, **test_data))
        self.db.commit()
