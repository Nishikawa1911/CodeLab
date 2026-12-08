"""
Барлық SQLAlchemy модельдерін осы жерде импорттаймыз, өйткені:
1. Alembic autogenerate жұмыс істеуі үшін `Base.metadata`-да барлық кесте тіркелуі керек;
2. relationship()-тердегі жол түріндегі (string) сілтемелер ("User", "Course", т.б.)
   SQLAlchemy mapper конфигурациясы кезінде дұрыс шешілуі үшін барлық класс жүктелген болуы керек.
"""
from app.core.database import Base  # noqa: F401
from app.models.enums import (  # noqa: F401
    CourseLevel,
    LessonStatus,
    ProgrammingLanguage,
    SubmissionStatus,
    TaskDifficulty,
    UserRole,
)
from app.models.user import User  # noqa: F401
from app.models.course import Course  # noqa: F401
from app.models.enrollment import Enrollment  # noqa: F401
from app.models.lesson import Lesson  # noqa: F401
from app.models.task import Task, TaskTest  # noqa: F401
from app.models.submission import Submission  # noqa: F401

# AIInteraction (app/ai_assistant/models.py) бұл жерде әдейі импортталмайды —
# ai_assistant модулі өз алдына оқшауланған (модульдік архитектура талабы).
# Оның орнына app/main.py екеуін де (app.models және app.ai_assistant.router
# арқылы жанама түрде app.ai_assistant.models) іске қосу кезінде жүктейді,
# сондықтан SQLAlchemy mapper конфигурациясы кезінде "User"/"Task" сияқты
# жол түріндегі сілтемелер дұрыс шешіледі.

__all__ = [
    "Base",
    "User",
    "UserRole",
    "Course",
    "CourseLevel",
    "ProgrammingLanguage",
    "Enrollment",
    "Lesson",
    "LessonStatus",
    "Task",
    "TaskTest",
    "TaskDifficulty",
    "Submission",
    "SubmissionStatus",
]
