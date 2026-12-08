"""Тапсырмалар (coding tasks) бизнес-логикасы."""
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.enums import UserRole
from app.models.task import Task
from app.models.user import User
from app.repositories.lesson_repository import LessonRepository
from app.repositories.submission_repository import SubmissionRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, db: Session):
        self.db = db
        self.task_repo = TaskRepository(db)
        self.lesson_repo = LessonRepository(db)
        self.submission_repo = SubmissionRepository(db)

    def list_by_lesson(self, lesson_id: uuid.UUID) -> list[Task]:
        return self.task_repo.get_by_lesson(lesson_id)

    def get_task_or_404(self, task_id: uuid.UUID) -> Task:
        task = self.task_repo.get_by_id_detailed(task_id)
        if task is None:
            raise NotFoundError("Тапсырма табылмады")
        return task

    def task_status_for_student(self, task_id: uuid.UUID, student_id: uuid.UUID) -> str:
        submissions = self.submission_repo.get_by_student_and_task(student_id, task_id)
        if not submissions:
            return "not_started"
        if any(s.is_final and s.score > 0 for s in submissions):
            return "completed"
        return "in_progress"

    def create_task(self, teacher: User, payload: TaskCreate) -> Task:
        lesson = self.lesson_repo.get_by_id(payload.lesson_id)
        if lesson is None:
            raise NotFoundError("Сабақ табылмады")
        self._ensure_owner_or_admin(lesson.course.teacher_id, teacher)

        data = payload.model_dump(exclude={"tests"})
        data["created_by_id"] = teacher.id
        # Enum кілттерін JSONB-де сақтау үшін string-ке түрлендіреміз
        data["starter_code"] = {
            (lang.value if hasattr(lang, "value") else lang): code
            for lang, code in payload.starter_code.items()
        }
        task = self.task_repo.create(data)

        if payload.tests:
            self.task_repo.add_tests(task, [t.model_dump() for t in payload.tests])
            self.db.refresh(task)
        return task

    def update_task(self, task_id: uuid.UUID, teacher: User, payload: TaskUpdate) -> Task:
        task = self.get_task_or_404(task_id)
        self._ensure_owner_or_admin(task.lesson.course.teacher_id, teacher)
        update_data = payload.model_dump(exclude_unset=True)
        if "starter_code" in update_data and update_data["starter_code"] is not None:
            update_data["starter_code"] = {
                (lang.value if hasattr(lang, "value") else lang): code
                for lang, code in update_data["starter_code"].items()
            }
        return self.task_repo.update(task, update_data)

    def delete_task(self, task_id: uuid.UUID, teacher: User) -> None:
        task = self.get_task_or_404(task_id)
        self._ensure_owner_or_admin(task.lesson.course.teacher_id, teacher)
        self.task_repo.delete(task)

    @staticmethod
    def _ensure_owner_or_admin(course_teacher_id: uuid.UUID, user: User) -> None:
        if user.role == UserRole.ADMIN:
            return
        if course_teacher_id != user.id:
            raise ForbiddenError("Бұл тапсырманы өзгертуге құқығыңыз жоқ")
