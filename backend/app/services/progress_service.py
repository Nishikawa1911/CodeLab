"""
Студенттің оқу прогресін есептеу бизнес-логикасы.

Бұл қабатта деректер қоймада қайталанбайды (денормализация жоқ) — прогресс
әрқашан нақты уақытта submissions/enrollments негізінде есептеледі. Үлкен
жүктеме кезінде нәтижені кэштеу (Redis) қосуға болады.
"""
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.repositories.course_repository import CourseRepository, EnrollmentRepository
from app.repositories.submission_repository import SubmissionRepository
from app.schemas.progress import ActivityPoint, CourseProgress, ProgressOverview, StudentRosterItem


class ProgressService:
    def __init__(self, db: Session):
        self.db = db
        self.enrollment_repo = EnrollmentRepository(db)
        self.submission_repo = SubmissionRepository(db)
        self.course_repo = CourseRepository(db)

    def get_overview(self, student_id: uuid.UUID) -> ProgressOverview:
        enrollments = self.enrollment_repo.get_by_student(student_id)
        final_submissions = self.submission_repo.get_all_final_by_student(student_id)

        completed_task_ids = {s.task_id for s in final_submissions if s.score > 0}
        total_points = sum(s.score for s in final_submissions)

        courses_progress: list[CourseProgress] = []
        total_tasks_all = 0
        total_completed_all = 0

        for enrollment in enrollments:
            course = enrollment.course
            total_tasks = sum(len(lesson.tasks) for lesson in course.lessons)
            completed_tasks = sum(
                1 for lesson in course.lessons for task in lesson.tasks if task.id in completed_task_ids
            )
            completed_lessons = sum(
                1
                for lesson in course.lessons
                if lesson.tasks and {t.id for t in lesson.tasks}.issubset(completed_task_ids)
            )
            total_tasks_all += total_tasks
            total_completed_all += completed_tasks

            courses_progress.append(
                CourseProgress(
                    course_id=course.id,
                    course_title=course.title,
                    total_lessons=len(course.lessons),
                    completed_lessons=completed_lessons,
                    total_tasks=total_tasks,
                    completed_tasks=completed_tasks,
                    progress_percent=round((completed_tasks / total_tasks * 100) if total_tasks else 0, 1),
                )
            )

        return ProgressOverview(
            total_points=total_points,
            completed_tasks=total_completed_all,
            total_tasks=total_tasks_all,
            streak_days=self._calculate_streak(student_id),
            courses=courses_progress,
            weekly_activity=self._weekly_activity(student_id),
        )

    def _calculate_streak(self, student_id: uuid.UUID) -> int:
        """Студент үздіксіз неше күн бойы кемінде бір рет код жіберген санын есептейді."""
        submissions = self.submission_repo.get_by_student(student_id, skip=0, limit=1000)
        if not submissions:
            return 0

        active_days = {s.submitted_at.date() for s in submissions}
        streak = 0
        cursor = datetime.now(timezone.utc).date()
        while cursor in active_days:
            streak += 1
            cursor -= timedelta(days=1)
        return streak

    def _weekly_activity(self, student_id: uuid.UUID) -> list[ActivityPoint]:
        """Соңғы 7 күндегі белсенділікті (жіберілген тапсырма саны) есептейді."""
        submissions = self.submission_repo.get_by_student(student_id, skip=0, limit=1000)
        counts: dict[str, int] = defaultdict(int)
        for s in submissions:
            day_key = s.submitted_at.date().isoformat()
            counts[day_key] += 1

        today = datetime.now(timezone.utc).date()
        points: list[ActivityPoint] = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            key = day.isoformat()
            tasks_solved = counts.get(key, 0)
            points.append(
                ActivityPoint(
                    date=key,
                    minutes=tasks_solved * 15,  # болжамды уақыт (нақты трекинг келесі кезеңде қосылады)
                    tasks_solved=tasks_solved,
                )
            )
        return points

    # --- Оқытушы кабинеті: курстың студенттер тізімі ---
    def get_course_roster(self, course_id: uuid.UUID) -> list[StudentRosterItem]:
        """
        Курсқа тіркелген барлық студенттердің прогресі мен жиынтық ұпайын
        қайтарады — Оқытушы кабинетінің "Студенттер" кестесі үшін.
        Иелік (ownership) тексеруі router/service шақырушы жағында жасалады.
        """
        course = self.course_repo.get_by_id_detailed(course_id)
        if course is None:
            return []

        task_ids = [task.id for lesson in course.lessons for task in lesson.tasks]
        total_tasks = len(task_ids)
        enrollments = self.enrollment_repo.get_by_course(course_id)

        roster: list[StudentRosterItem] = []
        for enrollment in enrollments:
            student = enrollment.student
            final_submissions = self.submission_repo.get_all_final_by_student_and_task_ids(
                student.id, task_ids
            )
            completed_task_ids = {s.task_id for s in final_submissions if s.score > 0}
            total_score = sum(s.score for s in final_submissions)
            last_submission_at = max((s.submitted_at for s in final_submissions), default=None)

            roster.append(
                StudentRosterItem(
                    student_id=student.id,
                    first_name=student.first_name,
                    last_name=student.last_name,
                    email=student.email,
                    enrolled_at=enrollment.enrolled_at.isoformat(),
                    total_tasks=total_tasks,
                    completed_tasks=len(completed_task_ids),
                    total_score=total_score,
                    progress_percent=round((len(completed_task_ids) / total_tasks * 100) if total_tasks else 0, 1),
                    last_submission_at=last_submission_at.isoformat() if last_submission_at else None,
                )
            )
        return roster
