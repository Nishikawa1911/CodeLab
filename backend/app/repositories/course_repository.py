"""Курстар мен тіркелулерге (enrollment) арналған репозиторий."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.course import Course
from app.models.enrollment import Enrollment
from app.repositories.base import BaseRepository


class CourseRepository(BaseRepository[Course]):
    def __init__(self, db: Session):
        super().__init__(Course, db)

    def get_all_with_teacher(self, skip: int = 0, limit: int = 100, category: str | None = None) -> list[Course]:
        stmt = select(Course).options(joinedload(Course.teacher), joinedload(Course.enrollments))
        if category and category.lower() != "барлығы":
            stmt = stmt.where(Course.category == category)
        stmt = stmt.offset(skip).limit(limit)
        return list(self.db.scalars(stmt).unique().all())

    def get_by_id_detailed(self, course_id: uuid.UUID) -> Course | None:
        stmt = (
            select(Course)
            .where(Course.id == course_id)
            .options(joinedload(Course.teacher), joinedload(Course.lessons), joinedload(Course.enrollments))
        )
        return self.db.scalars(stmt).unique().first()

    def get_by_teacher(self, teacher_id: uuid.UUID) -> list[Course]:
        stmt = select(Course).where(Course.teacher_id == teacher_id)
        return list(self.db.scalars(stmt).all())


class EnrollmentRepository(BaseRepository[Enrollment]):
    def __init__(self, db: Session):
        super().__init__(Enrollment, db)

    def get_by_student_and_course(self, student_id: uuid.UUID, course_id: uuid.UUID) -> Enrollment | None:
        stmt = select(Enrollment).where(
            Enrollment.student_id == student_id, Enrollment.course_id == course_id
        )
        return self.db.scalars(stmt).first()

    def get_by_student(self, student_id: uuid.UUID) -> list[Enrollment]:
        stmt = select(Enrollment).where(Enrollment.student_id == student_id).options(joinedload(Enrollment.course))
        return list(self.db.scalars(stmt).unique().all())

    def get_by_course(self, course_id: uuid.UUID) -> list[Enrollment]:
        """Курсқа тіркелген барлық студенттер (Оқытушы кабинеті — студенттер тізімі)."""
        stmt = (
            select(Enrollment)
            .where(Enrollment.course_id == course_id)
            .options(joinedload(Enrollment.student))
            .order_by(Enrollment.enrolled_at)
        )
        return list(self.db.scalars(stmt).unique().all())
