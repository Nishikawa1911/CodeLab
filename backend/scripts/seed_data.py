"""
Демо деректермен дерекқорды толтыратын скрипт (Frontend-тегі mockData.ts-ке сәйкес).

Іске қосу:
    python -m scripts.seed_data

Бұл команда демо пайдаланушыларды қосып, курстар каталогын да толық
толтырады (seed_more_courses + seed_language_courses).
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.course import Course
from app.models.enums import CourseLevel, ProgrammingLanguage, TaskDifficulty, UserRole
from app.models.lesson import Lesson
from app.models.task import Task, TaskTest
from app.models.user import User


DEMO_PASSWORD = settings.SEED_DEMO_PASSWORD or "password123"


def run() -> None:
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == "teacher@edu.kz").first():
            print("Демо деректер бұрын қосылған, қайта қосу қажет емес.")
            return

        teacher = User(
            email="teacher@edu.kz",
            hashed_password=hash_password(DEMO_PASSWORD),
            first_name="Асхат",
            last_name="Болатұлы",
            role=UserRole.TEACHER,
            bio="Программалау пәнінің оқытушысы, 8 жыл тәжірибе.",
        )
        student = User(
            email="student@edu.kz",
            hashed_password=hash_password(DEMO_PASSWORD),
            first_name="Аружан",
            last_name="Серікова",
            role=UserRole.STUDENT,
            student_group="ИС-21",
            course_number=2,
            bio="Backend дамытушы болуды армандаймын.",
        )
        admin = User(
            email="admin@edu.kz",
            hashed_password=hash_password(DEMO_PASSWORD),
            first_name="Әкімші",
            last_name="Жүйеаралов",
            role=UserRole.ADMIN,
        )
        db.add_all([teacher, student, admin])
        db.commit()
        db.refresh(teacher)
        db.refresh(student)

        course = Course(
            title="Python негіздері",
            description="Python тілінің синтаксисі, айнымалылар, циклдар мен функциялар",
            category="Backend",
            icon="🐍",
            cover_color="from-blue-500 to-indigo-600",
            level=CourseLevel.BEGINNER,
            language=ProgrammingLanguage.PYTHON,
            duration_weeks=8,
            rating=4.8,
            teacher_id=teacher.id,
        )
        db.add(course)
        db.commit()
        db.refresh(course)

        lesson = Lesson(
            course_id=course.id,
            title="Функциялар және аргументтер",
            description="Функция жазу, параметрлер мен қайтару мәндері",
            theory_content="# Функциялар\n\nPython-да функция `def` кілт сөзімен жарияланады...",
            order=1,
            duration_minutes=50,
        )
        db.add(lesson)
        db.commit()
        db.refresh(lesson)

        task = Task(
            lesson_id=lesson.id,
            created_by_id=teacher.id,
            title="Екі санның қосындысын табу",
            description="Берілген екі бүтін санды қабылдап, олардың қосындысын шығаратын функция жазыңыз.",
            difficulty=TaskDifficulty.EASY,
            points=10,
            hint='Python-да екі санды қосу үшін "+" операторын қолданыңыз.',
            starter_code={
                "python": "def solve(a, b):\n    # Кодты осында жазыңыз\n    pass",
                "javascript": "function solve(a, b) {\n  // Кодты осында жазыңыз\n}",
            },
        )
        db.add(task)
        db.commit()
        db.refresh(task)

        db.add_all(
            [
                TaskTest(task_id=task.id, input="solve(2, 3)", expected_output="5", is_hidden=False),
                TaskTest(task_id=task.id, input="solve(10, 15)", expected_output="25", is_hidden=False),
                TaskTest(task_id=task.id, input="solve(-5, 5)", expected_output="0", is_hidden=True),
            ]
        )
        db.commit()

        print("✅ Демо деректер сәтті қосылды:")
        shown = "password123" if DEMO_PASSWORD == "password123" else "(SEED_DEMO_PASSWORD мәні)"
        print(f"   Оқытушы: teacher@edu.kz / {shown}")
        print(f"   Студент: student@edu.kz / {shown}")
        print(f"   Әкімші:  admin@edu.kz / {shown}")
    finally:
        db.close()


if __name__ == "__main__":
    run()
    # Курстар каталогын толық толтыру (екеуі де идемпотентті)
    from scripts import seed_language_courses, seed_more_courses

    seed_more_courses.run()
    seed_language_courses.run()
