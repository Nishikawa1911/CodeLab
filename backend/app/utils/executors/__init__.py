"""
Код орындау executor-ларының dispatcher-і (Strategy паттерні).

`settings.CODE_EXECUTION_BACKEND` мәніне қарай ("subprocess" | "docker" |
"judge0") сәйкес модульге жібереді. `submission_service.py` мен жаңа
"custom run" endpoint-і ЕШҚАШАН нақты backend модулін тікелей импорттамайды —
тек осы файлдағы `execute_task` / `execute_custom`-ды шақырады. Осылайша
backend-ті ауыстыру үшін тек `.env`-дегі бір жолды өзгерту жеткілікті.
"""
from __future__ import annotations

from app.core.config import settings
from app.models.enums import ProgrammingLanguage
from app.utils.executors import docker_executor, judge0_executor, subprocess_executor
from app.utils.executors.base import CustomRunResult, RunReport

_BACKENDS = {
    "subprocess": subprocess_executor,
    "docker": docker_executor,
    "judge0": judge0_executor,
}


def _get_backend():
    backend = _BACKENDS.get(settings.CODE_EXECUTION_BACKEND)
    if backend is None:
        # Белгісіз мән берілсе — ең қауіпсіз әдепкіге (subprocess) түсеміз,
        # бірақ бұл конфигурация қатесі екенін логқа жазамыз.
        import logging

        logging.getLogger(__name__).warning(
            "Белгісіз CODE_EXECUTION_BACKEND=%r, 'subprocess'-ке ауыстырылды",
            settings.CODE_EXECUTION_BACKEND,
        )
        return subprocess_executor
    return backend


def execute_task(language: ProgrammingLanguage, code: str, tests: list) -> RunReport:
    return _get_backend().execute_task(language, code, tests)


def execute_custom(language: ProgrammingLanguage, code: str, stdin: str) -> CustomRunResult:
    return _get_backend().execute_custom(language, code, stdin)


__all__ = ["execute_task", "execute_custom", "RunReport", "CustomRunResult"]
