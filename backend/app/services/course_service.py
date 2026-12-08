"""Курстар мен оларға тіркелу бизнес-логикасы."""
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import AlreadyExistsError, ForbiddenError, NotFoundError
from app.models.course import Course
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.course_repository import CourseRepository, EnrollmentRepository
from app.repositories.lesson_repository import LessonRepository
from app.schemas.course import CourseCreate, CourseUpdate


class CourseService:
    def __init__(self, db: Session):
        self.db = db
        self.course_repo = CourseRepository(db)
        self.enrollment_repo = EnrollmentRepository(db)
        self.lesson_repo = LessonRepository(db)

    # --- Оқу (Read) операциялары ---
    def list_courses(self, category: str | None = None, skip: int = 0, limit: int = 100) -> list[Course]:
        return self.course_repo.get_all_with_teacher(skip=skip, limit=limit, category=category)

    def get_course_or_404(self, course_id: uuid.UUID) -> Course:
        course = self.course_repo.get_by_id_detailed(course_id)
        if course is None:
            raise NotFoundError("Курс табылмады")
        return course

    def completed_lessons_for_student(self, course: Course, student_id: uuid.UUID) -> int:
        """
        Студенттің курстағы аяқталған сабақтарының санын есептейді
        (сабақтың барлық тапсырмалары кем дегенде бір рет финалды түрде
        сәтті тапсырылған болса, сабақ "аяқталды" деп саналады).
        """
        from app.repositories.submission_repository import SubmissionRepository

        submission_repo = SubmissionRepository(self.db)
        final_submissions = submission_repo.get_all_final_by_student(student_id)
        completed_task_ids = {s.task_id for s in final_submissions if s.score > 0}

        completed_lessons = 0
        for lesson in course.lessons:
            task_ids = {t.id for t in lesson.tasks}
            if task_ids and task_ids.issubset(completed_task_ids):
                completed_lessons += 1
        return completed_lessons

    def is_student_enrolled(self, student_id: uuid.UUID, course_id: uuid.UUID) -> bool:
        return self.enrollment_repo.get_by_student_and_course(student_id, course_id) is not None

    # --- Жазу (Write) операциялары ---
    def create_course(self, teacher: User, payload: CourseCreate) -> Course:
        data = payload.model_dump()
        data["teacher_id"] = teacher.id
        return self.course_repo.create(data)

    def update_course(self, course_id: uuid.UUID, teacher: User, payload: CourseUpdate) -> Course:
        course = self.get_course_or_404(course_id)
        self._ensure_owner_or_admin(course, teacher)
        return self.course_repo.update(course, payload.model_dump(exclude_unset=True))

    def delete_course(self, course_id: uuid.UUID, teacher: User) -> None:
        course = self.get_course_or_404(course_id)
        self._ensure_owner_or_admin(course, teacher)
        self.course_repo.delete(course)

    def enroll_student(self, student: User, course_id: uuid.UUID) -> None:
        course = self.get_course_or_404(course_id)
        if self.is_student_enrolled(student.id, course.id):
            raise AlreadyExistsError("Сіз бұл курсқа бұрын тіркелгенсіз")
        self.enrollment_repo.create({"student_id": student.id, "course_id": course.id})

    def unenroll_student(self, student: User, course_id: uuid.UUID) -> None:
        enrollment = self.enrollment_repo.get_by_student_and_course(student.id, course_id)
        if enrollment is None:
            raise NotFoundError("Сіз бұл курсқа тіркелмегенсіз")
        self.enrollment_repo.delete(enrollment)

    def get_my_enrollments(self, student_id: uuid.UUID):
        return self.enrollment_repo.get_by_student(student_id)

    def ensure_teacher_owns_course(self, course_id: uuid.UUID, teacher: User) -> Course:
        """Курс иесі (немесе admin) екенін тексеріп, курсты қайтарады — Оқытушы
        кабинеті endpoint-тері (студенттер тізімі, бағалау) үшін ортақ тексеру."""
        course = self.get_course_or_404(course_id)
        self._ensure_owner_or_admin(course, teacher)
        return course

    @staticmethod
    def _ensure_owner_or_admin(course: Course, user: User) -> None:
        if user.role == UserRole.ADMIN:
            return
        if course.teacher_id != user.id:
            raise ForbiddenError("Бұл курсты өзгертуге құқығыңыз жоқ")
