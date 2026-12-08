"""Тапсырма (coding task) схемалары."""
import uuid
from datetime import datetime

from pydantic import Field

from app.models.enums import ProgrammingLanguage, TaskDifficulty
from app.schemas.common import ORMBaseModel


class TaskTestCreate(ORMBaseModel):
    input: str
    expected_output: str
    is_hidden: bool = False


class TaskTestPublic(ORMBaseModel):
    """Студентке көрсетілетін нұсқа: жасырын тест болса, күтілген нәтиже жасырылады."""

    id: uuid.UUID
    input: str
    expected_output: str | None = None
    is_hidden: bool

    @classmethod
    def from_model(cls, test) -> "TaskTestPublic":
        return cls(
            id=test.id,
            input=test.input,
            expected_output=None if test.is_hidden else test.expected_output,
            is_hidden=test.is_hidden,
        )


class TaskTestFull(ORMBaseModel):
    """Оқытушыға арналған — барлық өрістер толық көрінеді."""

    id: uuid.UUID
    input: str
    expected_output: str
    is_hidden: bool


class TaskBase(ORMBaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(default="", max_length=8000)
    hint: str | None = Field(default=None, max_length=2000)
    difficulty: TaskDifficulty = TaskDifficulty.EASY
    points: int = Field(default=10, ge=1, le=100)
    starter_code: dict[ProgrammingLanguage, str] = Field(default_factory=dict)


class TaskCreate(TaskBase):
    lesson_id: uuid.UUID
    tests: list[TaskTestCreate] = Field(default_factory=list, min_length=1)


class TaskUpdate(ORMBaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, max_length=8000)
    hint: str | None = Field(default=None, max_length=2000)
    difficulty: TaskDifficulty | None = None
    points: int | None = Field(default=None, ge=1, le=100)
    starter_code: dict[ProgrammingLanguage, str] | None = None


class TaskListItem(ORMBaseModel):
    """Тапсырмалар тізімінде көрсетілетін қысқаша ақпарат."""

    id: uuid.UUID
    lesson_id: uuid.UUID
    title: str
    difficulty: TaskDifficulty
    points: int
    status: str = "not_started"  # not_started | in_progress | completed (студент контекстінде)


class TaskDetail(TaskBase):
    """Тапсырманың толық сипаттамасы — виртуалды зертханада көрсетіледі."""

    id: uuid.UUID
    lesson_id: uuid.UUID
    tests: list[TaskTestPublic]
    status: str = "not_started"
    created_at: datetime


class TaskDetailForTeacher(TaskBase):
    """Оқытушыға арналған толық нұсқа — жасырын тесттердің жауаптарын да көреді."""

    id: uuid.UUID
    lesson_id: uuid.UUID
    tests: list[TaskTestFull]
    created_at: datetime
