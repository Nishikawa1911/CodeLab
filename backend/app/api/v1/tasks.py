"""Тапсырмалар (coding tasks) endpoint-тері."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_teacher
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import MessageResponse, SuccessResponse
from app.schemas.task import (
    TaskCreate,
    TaskDetail,
    TaskDetailForTeacher,
    TaskListItem,
    TaskTestFull,
    TaskTestPublic,
    TaskUpdate,
)
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("", response_model=SuccessResponse[list[TaskListItem]], summary="Сабақ бойынша тапсырмалар тізімі")
def list_tasks(
    lesson_id: uuid.UUID = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = TaskService(db)
    tasks = service.list_by_lesson(lesson_id)
    items = [
        TaskListItem(
            id=t.id,
            lesson_id=t.lesson_id,
            title=t.title,
            difficulty=t.difficulty,
            points=t.points,
            status=service.task_status_for_student(t.id, current_user.id)
            if current_user.role == UserRole.STUDENT
            else "not_started",
        )
        for t in tasks
    ]
    return SuccessResponse(data=items)


@router.get("/{task_id}", response_model=SuccessResponse[TaskDetail], summary="Тапсырманың толық сипаттамасы")
def get_task(task_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = TaskService(db)
    task = service.get_task_or_404(task_id)
    status_value = (
        service.task_status_for_student(task.id, current_user.id)
        if current_user.role == UserRole.STUDENT
        else "not_started"
    )
    data = TaskDetail(
        id=task.id,
        lesson_id=task.lesson_id,
        title=task.title,
        description=task.description,
        hint=task.hint,
        difficulty=task.difficulty,
        points=task.points,
        starter_code=task.starter_code,
        tests=[TaskTestPublic.from_model(t) for t in task.tests],
        status=status_value,
        created_at=task.created_at,
    )
    return SuccessResponse(data=data)


@router.get(
    "/{task_id}/full",
    response_model=SuccessResponse[TaskDetailForTeacher],
    summary="Тапсырманың толық нұсқасы (жасырын тесттермен бірге, тек оқытушы)",
)
def get_task_full(task_id: uuid.UUID, _teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    task = TaskService(db).get_task_or_404(task_id)
    data = TaskDetailForTeacher(
        id=task.id,
        lesson_id=task.lesson_id,
        title=task.title,
        description=task.description,
        hint=task.hint,
        difficulty=task.difficulty,
        points=task.points,
        starter_code=task.starter_code,
        tests=[TaskTestFull.model_validate(t) for t in task.tests],
        created_at=task.created_at,
    )
    return SuccessResponse(data=data)


@router.post("", response_model=SuccessResponse[TaskDetailForTeacher], status_code=201, summary="Жаңа тапсырма құру (оқытушы)")
def create_task(payload: TaskCreate, teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    task = TaskService(db).create_task(teacher, payload)
    data = TaskDetailForTeacher(
        id=task.id,
        lesson_id=task.lesson_id,
        title=task.title,
        description=task.description,
        hint=task.hint,
        difficulty=task.difficulty,
        points=task.points,
        starter_code=task.starter_code,
        tests=[TaskTestFull.model_validate(t) for t in task.tests],
        created_at=task.created_at,
    )
    return SuccessResponse(data=data)


@router.patch("/{task_id}", response_model=SuccessResponse[MessageResponse], summary="Тапсырманы өңдеу (оқытушы)")
def update_task(
    task_id: uuid.UUID,
    payload: TaskUpdate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    TaskService(db).update_task(task_id, teacher, payload)
    return SuccessResponse(data=MessageResponse(message="Тапсырма сәтті жаңартылды"))


@router.delete("/{task_id}", response_model=MessageResponse, summary="Тапсырманы жою (оқытушы)")
def delete_task(task_id: uuid.UUID, teacher: User = Depends(require_teacher), db: Session = Depends(get_db)):
    TaskService(db).delete_task(task_id, teacher)
    return MessageResponse(message="Тапсырма сәтті жойылды")
