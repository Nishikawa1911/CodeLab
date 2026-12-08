"""Сабақтар бизнес-логикасы."""
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.enums import LessonStatus, UserRole
from app.models.lesson import Lesson
from app.models.user import User
from app.repositories.course_repository import CourseRepository
from app.repositories.lesson_repository import LessonRepository
from app.repositories.submission_repository import SubmissionRepository
from app.schemas.lesson import LessonCreate, LessonUpdate


class LessonService:
    def __init__(self, db: Session):
        self.db = db
        self.lesson_repo = LessonRepository(db)
        self.course_repo = CourseRepository(db)
        self.submission_repo = SubmissionRepository(db)

    def list_by_course(self, course_id: uuid.UUID) -> list[Lesson]:
        return self.lesson_repo.get_by_course(course_id)

    def get_lesson_or_404(self, lesson_id: uuid.UUID) -> Lesson:
        lesson = self.lesson_repo.get_by_id_detailed(lesson_id)
        if lesson is None:
            raise NotFoundError("Сабақ табылмады")
        return lesson

    def lesson_status_for_student(self, lesson: Lesson, student_id: uuid.UUID) -> tuple[LessonStatus, int]:
        """
        Сабақтың студентке қатысты статусын және аяқталған тапсырма санын
        есептейді: алдыңғы сабақ толық аяқталмаса, келесі сабақ LOCKED болады.
        """
        final_submissions = self.submission_repo.get_all_final_by_student(student_id)
        completed_task_ids = {s.task_id for s in final_submissions if s.score > 0}

        task_ids = {t.id for t in lesson.tasks}
        completed_count = len(task_ids & completed_task_ids)

        if not task_ids:
            return LessonStatus.LOCKED, 0
        if completed_count == len(task_ids):
            return LessonStatus.COMPLETED, completed_count
        if completed_count > 0:
            return LessonStatus.IN_PROGRESS, completed_count

        # Алдыңғы сабақ (order - 1) толық аяқталмаса — бұл сабақ құлыпталған
        siblings = sorted(lesson.course.lessons, key=lambda l: l.order)
        idx = next((i for i, l in enumerate(siblings) if l.id == lesson.id), 0)
        if idx == 0:
            return LessonStatus.IN_PROGRESS, 0

        prev_lesson = siblings[idx - 1]
        prev_task_ids = {t.id for t in prev_lesson.tasks}
        if prev_task_ids and prev_task_ids.issubset(completed_task_ids):
            return LessonStatus.IN_PROGRESS, 0
        return LessonStatus.LOCKED, 0

    def create_lesson(self, teacher: User, payload: LessonCreate) -> Lesson:
        course = self.course_repo.get_by_id(payload.course_id)
        if course is None:
            raise NotFoundError("Курс табылмады")
        self._ensure_owner_or_admin(course.teacher_id, teacher)
        return self.lesson_repo.create(payload.model_dump())

    def update_lesson(self, lesson_id: uuid.UUID, teacher: User, payload: LessonUpdate) -> Lesson:
        lesson = self.get_lesson_or_404(lesson_id)
        self._ensure_owner_or_admin(lesson.course.teacher_id, teacher)
        return self.lesson_repo.update(lesson, payload.model_dump(exclude_unset=True))

    def delete_lesson(self, lesson_id: uuid.UUID, teacher: User) -> None:
        lesson = self.get_lesson_or_404(lesson_id)
        self._ensure_owner_or_admin(lesson.course.teacher_id, teacher)
        self.lesson_repo.delete(lesson)

    @staticmethod
    def _ensure_owner_or_admin(course_teacher_id: uuid.UUID, user: User) -> None:
        if user.role == UserRole.ADMIN:
            return
        if course_teacher_id != user.id:
            raise ForbiddenError("Бұл сабақты өзгертуге құқығыңыз жоқ")
