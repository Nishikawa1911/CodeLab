"""
Курстар каталогы мазмұнының тексерісі (дерекқорсыз).

Әр тапсырманың эталон шешімі (`solution`) нақты код орындау backend-і
(subprocess) арқылы барлық тесттерден өтуі керек — осылайша тапсырма
шарты, тесттер және күтілетін нәтижелер бір-біріне сәйкес екеніне көз
жеткіземіз. Компилятор/интерпретатор орнатылмаған тілдер өткізіледі (skip).
"""
import shutil
import uuid
from types import SimpleNamespace

import pytest

from app.models.enums import CourseLevel, ProgrammingLanguage, TaskDifficulty
from app.utils.executors import subprocess_executor as executor
from scripts.course_content import ALL_COURSES

_TOOLS = {
    ProgrammingLanguage.PYTHON: ["python3"],
    ProgrammingLanguage.JAVASCRIPT: ["node"],
    ProgrammingLanguage.CPP: ["g++"],
    ProgrammingLanguage.JAVA: ["javac", "java"],
    ProgrammingLanguage.CSHARP: ["mcs", "mono"],
}


def _cases():
    for course in ALL_COURSES:
        for lesson in course["lessons"]:
            for task in lesson["tasks"]:
                for lang, code in task["solution"].items():
                    yield pytest.param(task, lang, code, id=f"{course['language']}:{task['title']}:{lang}")


def test_course_metadata_is_valid():
    titles = set()
    for course in ALL_COURSES:
        assert course["title"] not in titles
        titles.add(course["title"])
        CourseLevel(course["level"])
        ProgrammingLanguage(course["language"])
        assert course["lessons"], course["title"]
        for lesson in course["lessons"]:
            assert len(lesson["theory"]) > 300, lesson["title"]
            for task in lesson["tasks"]:
                TaskDifficulty(task["difficulty"])
                assert task["tests"] and any(not hidden for _, _, hidden in task["tests"]), task["title"]
                # Студент таңдай алатын әр тілдің бастапқы коды және эталон шешімі бар
                assert set(task["starter"]) == set(task["solution"]), task["title"]


@pytest.mark.parametrize("task,lang,code", list(_cases()))
def test_reference_solution_passes_all_tests(task, lang, code):
    language = ProgrammingLanguage(lang)
    missing = [t for t in _TOOLS[language] if shutil.which(t) is None]
    if missing:
        pytest.skip(f"орнатылмаған: {', '.join(missing)}")
    tests = [SimpleNamespace(id=uuid.uuid4(), input=i, expected_output=o) for i, o, _ in task["tests"]]
    report = executor.execute_task(language, code, tests)
    assert not report.infra_error, report.error_message
    failed = [(t.input, t.expected_output, t.actual_output) for t in report.test_results if not t.passed]
    assert report.all_passed, failed or report.error_message

