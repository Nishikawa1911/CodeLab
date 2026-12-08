"""Курстар мен тіркелулерге (enrollment) қатысты endpoint-тер."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_student, require_teacher
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse
from app.schemas.course import CourseCreate, CourseRead, CourseUpdate, CourseWithProgress
from app.schemas.progress import StudentRosterItem
from app.services.course_service import CourseService
from app.services.progress_service import ProgressService

router = APIRouter(prefix="/courses", tags=["Courses"])


def _to_course_with_progress(service: CourseService, course, user: User | None) -> CourseWithProgress:
    completed_lessons = 0
    is_enrolled = False
    if user is not None and user.role == UserRole.STUDENT:
        completed_lessons = service.completed_lessons_for_student(course, user.id)
        is_enrolled = service.is_student_enrolled(user.id, course.id)

    return CourseWithProgress(
        id=course.id,
        title=course.title,
        description=course.description,
        category=course.category,
        icon=course.icon,
        cover_color=course.cover_color,
        level=course.level,
        language=course.language,
        duration_weeks=course.duration_weeks,
        rating=course.rating,
        teacher=course.teacher,
        total_lessons=course.total_lessons,
        students_count=course.students_count,
        created_at=course.created_at,
        completed_lessons=completed_lessons,
        is_enrolled=is_enrolled,
    )


@router.get("", response_model=SuccessResponse[list[CourseWithProgress]], summary="Барлық курстар тізімі")
def list_courses(
    category: str | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = CourseService(db)
    courses = service.list_courses(category=category, skip=skip, limit=limit)
    data = [_to_course_with_progress(service, c, current_user) for c in courses]
    return SuccessResponse(data=data)


@router.get("/my", response_model=SuccessResponse[list[CourseWithProgress]], summary="Менің тіркелген курстарым")
def my_courses(current_user: User = Depends(require_student), db: Session = Depends(get_db)):
    service = CourseService(db)
    enrollments = service.get_my_enrollments(current_user.id)
    data = [_to_course_with_progress(service, e.course, current_user) for e in enrollments]
    return SuccessResponse(data=data)


@router.get("/{course_id}", response_model=SuccessResponse[CourseWithProgress], summary="Курс туралы толық ақпарат")
def get_course(course_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = CourseService(db)
    course = service.get_course_or_404(course_id)
    return SuccessResponse(data=_to_course_with_progress(service, course, current_user))


@router.post(
    "",
    response_model=SuccessResponse[CourseRead],
    status_code=201,
    summary="Жаңа курс құру (оқытушы/әкімші)",
)
def create_course(payload: CourseCreate, teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    course = CourseService(db).create_course(teacher, payload)
    return SuccessResponse(data=CourseRead.model_validate(course))


@router.patch(
    "/{course_id}",
    response_model=SuccessResponse[CourseRead],
    summary="Курсты өңдеу (авторы/әкімші)",
)
def update_course(
    course_id: uuid.UUID,
    payload: CourseUpdate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    course = CourseService(db).update_course(course_id, teacher, payload)
    return SuccessResponse(data=CourseRead.model_validate(course))


@router.delete("/{course_id}", response_model=MessageResponse, summary="Курсты жою (авторы/әкімші)")
def delete_course(course_id: uuid.UUID, teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    CourseService(db).delete_course(course_id, teacher)
    return MessageResponse(message="Курс сәтті жойылды")


@router.post("/{course_id}/enroll", response_model=MessageResponse, summary="Курсқа тіркелу (студент)")
def enroll_course(course_id: uuid.UUID, student: User = Depends(require_student), db: Session = Depends(get_db)):
    CourseService(db).enroll_student(student, course_id)
    return MessageResponse(message="Курсқа сәтті тіркелдіңіз")


@router.delete("/{course_id}/enroll", response_model=MessageResponse, summary="Курстан тіркелуді болдырмау (студент)")
def unenroll_course(course_id: uuid.UUID, student: User = Depends(require_student), db: Session = Depends(get_db)):
    CourseService(db).unenroll_student(student, course_id)
    return MessageResponse(message="Курстан тіркелу болдырылмады")


@router.get(
    "/{course_id}/students",
    response_model=SuccessResponse[list[StudentRosterItem]],
    summary="Курсқа тіркелген студенттер тізімі мен прогресі (Оқытушы кабинеті)",
)
def list_course_students(
    course_id: uuid.UUID,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    CourseService(db).ensure_teacher_owns_course(course_id, teacher)
    roster = ProgressService(db).get_course_roster(course_id)
    return SuccessResponse(data=roster)
