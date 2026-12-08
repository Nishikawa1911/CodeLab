"""Тапсырма шешімін жіберу (submission) схемалары."""
import uuid
from datetime import datetime

from pydantic import Field

from app.models.enums import ProgrammingLanguage, SubmissionStatus
from app.schemas.common import ORMBaseModel


class SubmissionCreate(ORMBaseModel):
    task_id: uuid.UUID
    language: ProgrammingLanguage
    code: str = Field(min_length=1, max_length=20000)
    # is_final=False → "Кодты орындау" (тек көрінетін тесттер), True → "Тапсыру" (барлық тест + ұпай)
    is_final: bool = False


class ExecuteRequest(ORMBaseModel):
    """
    Тапсырмаға (тестке) байланыссыз, еркін stdin-мен жай орындау —
    зертхана интерфейсіндегі "Input" өрісі үшін. Submission ретінде
    сақталмайды, тек нәтижесін қайтарады.
    """

    language: ProgrammingLanguage
    code: str = Field(min_length=1, max_length=20000)
    stdin: str = Field(default="", max_length=10000)


class ExecuteResponse(ORMBaseModel):
    stdout: str
    stderr: str
    execution_time_ms: int
    timed_out: bool
    compile_error: bool
    success: bool


class TestResultItem(ORMBaseModel):
    test_id: uuid.UUID
    passed: bool
    input: str
    expected_output: str
    actual_output: str


class SubmissionRead(ORMBaseModel):
    id: uuid.UUID
    task_id: uuid.UUID
    student_id: uuid.UUID
    language: ProgrammingLanguage
    code: str
    status: SubmissionStatus
    console_output: str | None
    error_message: str | None
    test_results: list[TestResultItem]
    score: int
    is_final: bool
    execution_time_ms: int | None = None
    teacher_feedback: str | None = None
    graded_by_teacher: bool = False
    submitted_at: datetime


class SubmissionSummary(ORMBaseModel):
    """Тапсырмалар тарихы тізімінде қолданылатын қысқаша нұсқа."""

    id: uuid.UUID
    task_id: uuid.UUID
    status: SubmissionStatus
    score: int
    is_final: bool
    execution_time_ms: int | None = None
    graded_by_teacher: bool = False
    submitted_at: datetime


class SubmissionGradeUpdate(ORMBaseModel):
    """Оқытушының қолмен бағалауы — автоматты ұпайдың үстінен өзгерту + пікір қалдыру."""

    score: int = Field(ge=0, le=1000)
    feedback: str | None = Field(default=None, max_length=4000)
