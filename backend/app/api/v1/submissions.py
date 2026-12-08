"""Тапсырма шешімдерін жіберу (submissions) endpoint-тері."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student, require_teacher
from app.models.user import User
from app.schemas.common import SuccessResponse
from app.schemas.submission import (
    ExecuteRequest,
    ExecuteResponse,
    SubmissionCreate,
    SubmissionGradeUpdate,
    SubmissionRead,
    SubmissionSummary,
)
from app.services.submission_service import SubmissionService
from app.utils.executors import execute_custom

router = APIRouter(prefix="/submissions", tags=["Submissions"])


@router.post(
    "/execute",
    response_model=SuccessResponse[ExecuteResponse],
    summary="Тапсырмаға байланыссыз еркін кодты stdin-мен орындау (Input өрісі)",
)
def execute_custom_code(payload: ExecuteRequest, _student: User = Depends(require_student)):
    """
    Зертхана интерфейсіндегі "Input" өрісі үшін: студент кодты белгілі бір
    тапсырма тесттеріне қарсы емес, өзі енгізген stdin мәнімен тез тексеріп
    көргісі келгенде қолданылады. Нәтиже базаға сақталмайды (submission
    жасалмайды) — тек консольге шығарылады.
    """
    report = execute_custom(payload.language, payload.code, payload.stdin)
    return SuccessResponse(
        data=ExecuteResponse(
            stdout=report.stdout,
            stderr=report.stderr,
            execution_time_ms=report.execution_time_ms,
            timed_out=report.timed_out,
            compile_error=report.compile_error,
            success=report.success,
        )
    )


@router.post(
    "",
    response_model=SuccessResponse[SubmissionRead],
    status_code=201,
    summary="Кодты жіберу (орындау немесе тапсыру)",
)
def create_submission(
    payload: SubmissionCreate,
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    submission = SubmissionService(db).submit_code(student.id, payload)
    return SuccessResponse(data=SubmissionRead.model_validate(submission))


@router.get(
    "",
    response_model=SuccessResponse[list[SubmissionSummary]],
    summary="Менің барлық жіберілген шешімдерімнің тарихы",
)
def list_my_submissions(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    student: User = Depends(require_student),
    db: Session = Depends(get_db),
):
    submissions = SubmissionService(db).get_history(student.id, skip=skip, limit=limit)
    return SuccessResponse(data=[SubmissionSummary.model_validate(s) for s in submissions])


@router.get(
    "/task/{task_id}",
    response_model=SuccessResponse[list[SubmissionRead]],
    summary="Белгілі бір тапсырма бойынша жіберілген шешімдер тарихы",
)
def list_task_submissions(task_id: uuid.UUID, student: User = Depends(require_student), db: Session = Depends(get_db)):
    submissions = SubmissionService(db).get_task_history(student.id, task_id)
    return SuccessResponse(data=[SubmissionRead.model_validate(s) for s in submissions])


@router.get(
    "/{submission_id}",
    response_model=SuccessResponse[SubmissionRead],
    summary="Белгілі бір шешімнің толық нәтижесін алу",
)
def get_submission(submission_id: uuid.UUID, _student: User = Depends(require_student), db: Session = Depends(get_db)):
    submission = SubmissionService(db).get_submission_or_404(submission_id)
    return SuccessResponse(data=SubmissionRead.model_validate(submission))


@router.patch(
    "/{submission_id}/grade",
    response_model=SuccessResponse[SubmissionRead],
    summary="Шешімді қолмен бағалау + пікір қалдыру (курс авторы-оқытушы)",
)
def grade_submission(
    submission_id: uuid.UUID,
    payload: SubmissionGradeUpdate,
    teacher: User = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    submission = SubmissionService(db).grade_submission(submission_id, teacher, payload)
    return SuccessResponse(data=SubmissionRead.model_validate(submission))
