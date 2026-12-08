"""Студенттің кодын қабылдау, орындау және нәтижесін сақтау бизнес-логикасы."""
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.enums import SubmissionStatus, UserRole
from app.models.submission import Submission
from app.models.user import User
from app.repositories.submission_repository import SubmissionRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.submission import SubmissionCreate, SubmissionGradeUpdate
from app.utils.executors import RunReport, execute_task


def classify_status(report: RunReport) -> SubmissionStatus:
    """
    Executor қайтарған "нейтрал" RunReport-ты judge-стиліндегі 5 статустың
    біріне түрлендіреді:
        COMPILATION_ERROR → TIME_LIMIT_EXCEEDED → RUNTIME_ERROR →
        ACCEPTED → WRONG_ANSWER (басымдық осы ретпен тексеріледі)
    """
    if report.compile_error:
        return SubmissionStatus.COMPILATION_ERROR
    if report.timed_out:
        return SubmissionStatus.TIME_LIMIT_EXCEEDED
    if report.error_message and not report.test_results:
        return SubmissionStatus.RUNTIME_ERROR
    if report.all_passed:
        return SubmissionStatus.ACCEPTED
    # Тесттердің ішінде орындалу қатесі болса (кейбіреуі "[Қате] ..." деп
    # белгіленген) — бұл да RUNTIME_ERROR, әйтпесе жәй WRONG_ANSWER.
    if any(not t.passed and t.actual_output.startswith("[Қате]") for t in report.test_results):
        return SubmissionStatus.RUNTIME_ERROR
    return SubmissionStatus.WRONG_ANSWER


class SubmissionService:
    def __init__(self, db: Session):
        self.db = db
        self.submission_repo = SubmissionRepository(db)
        self.task_repo = TaskRepository(db)

    def submit_code(self, student_id: uuid.UUID, payload: SubmissionCreate) -> Submission:
        """
        Кодты орындайды (Run) немесе ресми тапсыру (Submit) ретінде өңдейді.

        - is_final=False ("Кодты орындау"): тек студентке көрінетін тесттер
          қолданылады, ұпай есептелмейді.
        - is_final=True ("Тапсыру"): жасырын тесттер де қосылады, барлық
          тест өтсе — тапсырма ұпайы беріледі.
        """
        task = self.task_repo.get_by_id_detailed(payload.task_id)
        if task is None:
            raise NotFoundError("Тапсырма табылмады")

        visible_tests = [t for t in task.tests if not t.is_hidden]
        tests_to_run = task.tests if payload.is_final else (visible_tests or task.tests)

        report = execute_task(payload.language, payload.code, tests_to_run)

        if report.infra_error:
            # Sandbox/Docker/Judge0 инфрақұрылымы қолжетімсіз — бұл студенттің
            # кодына қатысы жоқ, сондықтан RUNTIME_ERROR-мен шатастырмаймыз,
            # дегенмен submission жазбасын сақтап, қате хабарын көрсетеміз.
            status = SubmissionStatus.RUNTIME_ERROR
        else:
            status = classify_status(report)

        score = task.points if (payload.is_final and status == SubmissionStatus.ACCEPTED) else 0

        submission = self.submission_repo.create(
            {
                "task_id": task.id,
                "student_id": student_id,
                "language": payload.language,
                "code": payload.code,
                "status": status,
                "console_output": report.console_output,
                "error_message": report.error_message,
                "test_results": [
                    {
                        "test_id": str(r.test_id),
                        "passed": r.passed,
                        "input": r.input,
                        "expected_output": r.expected_output,
                        "actual_output": r.actual_output,
                    }
                    for r in report.test_results
                ],
                "score": score,
                "is_final": payload.is_final,
                "execution_time_ms": report.execution_time_ms,
            }
        )
        return submission

    def get_history(self, student_id: uuid.UUID, skip: int = 0, limit: int = 50) -> list[Submission]:
        return self.submission_repo.get_by_student(student_id, skip=skip, limit=limit)

    def get_task_history(self, student_id: uuid.UUID, task_id: uuid.UUID) -> list[Submission]:
        return self.submission_repo.get_by_student_and_task(student_id, task_id)

    def get_submission_or_404(self, submission_id: uuid.UUID) -> Submission:
        submission = self.submission_repo.get_by_id(submission_id)
        if submission is None:
            raise NotFoundError("Жіберілген шешім табылмады")
        return submission

    def grade_submission(
        self, submission_id: uuid.UUID, teacher: User, payload: SubmissionGradeUpdate
    ) -> Submission:
        """
        Оқытушының қолмен бағалауы (Оқытушы кабинеті): автоматты ұпайдың
        үстінен нақты ұпай қойып, пікір (feedback) қалдырады. Тек сол
        тапсырма тиесілі курстың авторы (немесе admin) ғана бағалай алады.
        """
        submission = self.get_submission_or_404(submission_id)

        course = submission.task.lesson.course
        if teacher.role != UserRole.ADMIN and course.teacher_id != teacher.id:
            raise ForbiddenError("Бұл шешімді бағалауға құқығыңыз жоқ")

        submission.score = payload.score
        submission.teacher_feedback = payload.feedback
        submission.graded_by_teacher = True
        self.db.add(submission)
        self.db.commit()
        self.db.refresh(submission)
        return submission
