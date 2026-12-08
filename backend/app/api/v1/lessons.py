"""Сабақтар (lessons) endpoint-тері."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_teacher
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse
from app.schemas.lesson import LessonCreate, LessonRead, LessonUpdate, LessonWithProgress
from app.services.lesson_service import LessonService

router = APIRouter(prefix="/lessons", tags=["Lessons"])


def _to_lesson_with_progress(service: LessonService, lesson, user: User) -> LessonWithProgress:
    status_value, completed_tasks = (
        service.lesson_status_for_student(lesson, user.id)
        if user.role == UserRole.STUDENT
        else (None, 0)
    )
    return LessonWithProgress(
        id=lesson.id,
        course_id=lesson.course_id,
        title=lesson.title,
        description=lesson.description,
        theory_content=lesson.theory_content,
        order=lesson.order,
        duration_minutes=lesson.duration_minutes,
        tasks_count=lesson.tasks_count,
        created_at=lesson.created_at,
        status=status_value or "in_progress",
        completed_tasks=completed_tasks,
    )


@router.get("", response_model=SuccessResponse[list[LessonWithProgress]], summary="Курс бойынша сабақтар тізімі")
def list_lessons(
    course_id: uuid.UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = LessonService(db)
    lessons = service.list_by_course(course_id)
    return SuccessResponse(data=[_to_lesson_with_progress(service, l, current_user) for l in lessons])


@router.get("/{lesson_id}", response_model=SuccessResponse[LessonWithProgress], summary="Сабақ туралы толық ақпарат")
def get_lesson(lesson_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = LessonService(db)
    lesson = service.get_lesson_or_404(lesson_id)
    return SuccessResponse(data=_to_lesson_with_progress(service, lesson, current_user))


@router.post("", response_model=SuccessResponse[LessonRead], status_code=201, summary="Жаңа сабақ құру (оқытушы)")
def create_lesson(payload: LessonCreate, teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    lesson = LessonService(db).create_lesson(teacher, payload)
    return SuccessResponse(data=LessonRead.model_validate(lesson))


@router.patch("/{lesson_id}", response_model=SuccessResponse[LessonRead], summary="Сабақты өңдеу (оқытушы)")
def update_lesson(
    lesson_id: uuid.UUID,
    payload: LessonUpdate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    lesson = LessonService(db).update_lesson(lesson_id, teacher, payload)
    return SuccessResponse(data=LessonRead.model_validate(lesson))


@router.delete("/{lesson_id}", response_model=MessageResponse, summary="Сабақты жою (оқытушы)")
def delete_lesson(lesson_id: uuid.UUID, teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    LessonService(db).delete_lesson(lesson_id, teacher)
    return MessageResponse(message="Сабақ сәтті жойылды")
