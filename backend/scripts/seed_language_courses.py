"""
Курстар бөлімін бағдарламалау пәндерімен толтырады:
JavaScript (кеңейтілген), C++, C#, Java және «Алгоритмдеу негіздері».

Іске қосу (алдымен `python -m scripts.seed_data` орындалған болуы керек):
    python -m scripts.seed_language_courses

Скрипт идемпотентті: курс/сабақ/тапсырма атауы бойынша бұрын жоқ болса ғана
қосылады, сондықтан қайта іске қосу қауіпсіз. Бұрынғы қысқа (үлгі) теория
мәтіндері толық нұсқасымен ауыстырылады.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.core.database import SessionLocal
from app.models.course import Course
from app.models.enums import CourseLevel, ProgrammingLanguage, TaskDifficulty
from app.models.lesson import Lesson
from app.models.user import User
from scripts.course_content import ALL_COURSES
from scripts.seed_more_courses import add_task, get_or_create_course, get_or_create_lesson

# Осыдан қысқа теория — бұрынғы seed-тегі «...» деп аяқталатын үлгі мәтін.
_STUB_THEORY_MAX_LEN = 200


def seed_course(db, teacher, data: dict) -> tuple[Course, int, int]:
    course, _ = get_or_create_course(
        db,
        title=data["title"],
        description=data["description"],
        category=data["category"],
        icon=data["icon"],
        cover_color=data["cover_color"],
        level=CourseLevel(data["level"]),
        language=ProgrammingLanguage(data["language"]),
        duration_weeks=data["duration_weeks"],
        rating=data["rating"],
        teacher_id=teacher.id,
    )
    new_lessons = new_tasks = 0
    for order, lesson_data in enumerate(data["lessons"], start=1):
        lesson, created = get_or_create_lesson(
            db, course,
            title=lesson_data["title"],
            description=lesson_data["description"],
            theory_content=lesson_data["theory"].strip() + "\n",
            order=order,
            duration_minutes=lesson_data["duration_minutes"],
        )
        new_lessons += created
        if not created and len(lesson.theory_content or "") < _STUB_THEORY_MAX_LEN:
            lesson.theory_content = lesson_data["theory"].strip() + "\n"
            db.commit()

        before = len(lesson.tasks)
        for t in lesson_data["tasks"]:
            add_task(
                db, lesson, teacher,
                t["title"], t["description"], TaskDifficulty(t["difficulty"]), t["points"], t["hint"],
                t["starter"], t["tests"],
            )
        db.refresh(lesson)
        new_tasks += len(lesson.tasks) - before
    return course, new_lessons, new_tasks


def run() -> None:
    db = SessionLocal()
    try:
        teacher = db.query(User).filter(User.email == "teacher@edu.kz").first()
        if teacher is None:
            print("Алдымен негізгі демо деректерді қосыңыз: python -m scripts.seed_data")
            return
        for data in ALL_COURSES:
            course, nl, nt = seed_course(db, teacher, data)
            print(f"   - {course.title}: +{nl} сабақ, +{nt} тапсырма")
        print("✅ Курстар каталогы толтырылды.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
