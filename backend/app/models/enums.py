"""Жоба бойында қолданылатын барлық enum (аталған жиын) типтері."""
import enum


class UserRole(str, enum.Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"


class ProgrammingLanguage(str, enum.Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    CPP = "cpp"
    JAVA = "java"
    CSHARP = "csharp"


class CourseLevel(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class TaskDifficulty(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class SubmissionStatus(str, enum.Enum):
    """
    Автоматты бағалау жүйесінің статустары (Judge0/Codeforces стиліндегі
    классикалық judge статустарына сәйкес):
      - PENDING: кезекте тұр (асинхронды орындау үшін, қазір синхронды жұмыс істейді)
      - ACCEPTED: барлық тест өтті
      - WRONG_ANSWER: код орындалды, бірақ нәтиже күтілгенмен сәйкес келмеді
      - RUNTIME_ERROR: код орындалу кезінде қатемен аяқталды (exception, segfault, т.б.)
      - TIME_LIMIT_EXCEEDED: орындау уақыты лимиттен асты
      - COMPILATION_ERROR: компиляцияланатын тіл (C++/Java/C#) компиляция кезінде қателесті
    """

    PENDING = "pending"
    ACCEPTED = "accepted"
    WRONG_ANSWER = "wrong_answer"
    RUNTIME_ERROR = "runtime_error"
    TIME_LIMIT_EXCEEDED = "time_limit_exceeded"
    COMPILATION_ERROR = "compilation_error"


class LessonStatus(str, enum.Enum):
    """Студентке қатысты сабақ статусы (прогресске байланысты есептеледі)."""

    LOCKED = "locked"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
