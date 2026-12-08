"""Студенттің оқу прогресіне қатысты схемалар (агрегацияланған статистика)."""
import uuid

from pydantic import Field

from app.schemas.common import ORMBaseModel


class CourseProgress(ORMBaseModel):
    course_id: uuid.UUID
    course_title: str
    total_lessons: int
    completed_lessons: int
    total_tasks: int
    completed_tasks: int
    progress_percent: float = Field(ge=0, le=100)


class ActivityPoint(ORMBaseModel):
    """Апталық/күнделікті белсенділік графигі үшін нүкте."""

    date: str
    minutes: int
    tasks_solved: int


class ProgressOverview(ORMBaseModel):
    """`/progress` endpoint-інің толық жауабы — Dashboard бетіне сәйкес келеді."""

    total_points: int
    completed_tasks: int
    total_tasks: int
    streak_days: int
    courses: list[CourseProgress]
    weekly_activity: list[ActivityPoint]


class StudentRosterItem(ORMBaseModel):
    """Оқытушы кабинетіндегі 'Студенттер тізімі' кестесінің бір жолы."""

    student_id: uuid.UUID
    first_name: str
    last_name: str
    email: str
    enrolled_at: str
    total_tasks: int
    completed_tasks: int
    total_score: int
    progress_percent: float = Field(ge=0, le=100)
    last_submission_at: str | None = None
