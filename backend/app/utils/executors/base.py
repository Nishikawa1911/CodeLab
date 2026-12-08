"""
Код орындау executor-лары үшін ортақ интерфейс пен деректер құрылымдары.

Бұл модуль үш түрлі backend-ке ортақ: `subprocess_executor` (хост жүйеде
тікелей), `docker_executor` (оқшауланған контейнер) және `judge0_executor`
(сыртқы Judge0 CE қызметі). Әрқайсысы осы файлдағы `RunReport`-ты
қайтаратын `execute_task(...)` және `execute_custom(...)` функцияларын
іске асырады — осылайша `submission_service.py` қай backend
қолданылғанына қарамастан бірдей жұмыс істейді (Strategy паттерні).
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field


@dataclass
class SingleTestResult:
    test_id: uuid.UUID
    input: str
    expected_output: str
    actual_output: str
    passed: bool


@dataclass
class RunReport:
    """Код орындаудың жалпы нәтижесі — Submission моделіне сақтауға дайын."""

    console_output: str = ""
    error_message: str | None = None
    test_results: list[SingleTestResult] = field(default_factory=list)

    execution_time_ms: int = 0
    timed_out: bool = False
    compile_error: bool = False
    # Тіл/орта сервер жағында қолжетімсіз болса (мыс. g++ орнатылмаған,
    # Docker daemon істемей тұр, Judge0 жауап бермейді) — "инфра" қатесі,
    # бұл студенттің кодына қатысы жоқ, сондықтан RUNTIME_ERROR-ға
    # есептелмейді, арнайы хабарланады.
    infra_error: bool = False

    @property
    def all_passed(self) -> bool:
        return bool(self.test_results) and all(t.passed for t in self.test_results)

    @property
    def passed_count(self) -> int:
        return sum(1 for t in self.test_results if t.passed)


@dataclass
class CustomRunResult:
    """Тапсырмаға байланыссыз, еркін stdin-мен жай орындау нәтижесі ("Input" өрісі)."""

    stdout: str = ""
    stderr: str = ""
    execution_time_ms: int = 0
    timed_out: bool = False
    compile_error: bool = False
    infra_error: bool = False

    @property
    def success(self) -> bool:
        return not self.timed_out and not self.compile_error and not self.infra_error and not self.stderr.strip()
