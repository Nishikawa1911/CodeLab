"""
"judge0" backend — кодты сырттағы Judge0 CE (Community Edition) қызметіне
HTTP REST API арқылы жіберіп, сол жақта орындатады.

Judge0 — дайын, ашық кодты "Code Execution as a Service" жүйесі
(https://github.com/judge0/judge0). Ол өзі ішінде изолят (isolate — Linux
sandbox, cgroups пен seccomp негізінде), Redis кезек және бірнеше worker
контейнерінен тұрады, яғни біздің backend-ке Docker/sandbox логикасын өзіміз
жазудың қажеті жоқ — тек REST API-ге сұраныс жіберіп, нәтижені аламыз.

ҚАЛАЙ ІСКЕ ҚОСУ (жеке серверде/компьютерде):
    1. Judge0-дің ресми docker-compose.yml файлын алыңыз:
       `git clone https://github.com/judge0/judge0.git && cd judge0`
    2. `docker-compose up -d db redis server workers`
       (бұл Judge0-дің өз қызметін 2358-портта көтереді)
    3. Біздің backend-тің `.env` файлында:
       CODE_EXECUTION_BACKEND=judge0
       JUDGE0_URL=http://localhost:2358
    4. Дайын — `submission_service.py` енді әр кодты осы Judge0
       инстансына жібереді.

Бұл модуль `httpx` (синхронды, `wait=true` режимінде — демо/оқу жобасы үшін
жеткілікті қарапайымдылық; production-да async polling — ``POST
/submissions`` (wait=false) содан соң ``GET /submissions/{token}`` арқылы
— масштабталуға ыңғайлырақ) арқылы Judge0-дің "Submissions" endpoint-іне
сұраныс жібереді:

    POST {JUDGE0_URL}/submissions?base64_encoded=true&wait=true
    {
        "source_code": "<base64>",
        "language_id": 71,              # Python 3 (Judge0-дің LANGUAGE тізімінен)
        "stdin": "<base64>",
        "expected_output": "<base64>",  # берілсе, Judge0 өзі Accepted/Wrong Answer
                                         # статусын қайтарады (салыстыруды өзі жасайды)
        "cpu_time_limit": 5,
        "memory_limit": 262144          # KB
    }

Жауап (`status.id`) Judge0-дің өз ішкі статустарын қайтарады (3=Accepted,
4=Wrong Answer, 5=TLE, 6=Compilation Error, 7-12=әртүрлі runtime қателер,
13=Internal Error) — біз оны `SubmissionStatus`-қа төменде сәйкестендіреміз.
"""
from __future__ import annotations

import base64
import uuid

import httpx

from app.core.config import settings
from app.models.enums import ProgrammingLanguage
from app.utils.executors.base import CustomRunResult, RunReport, SingleTestResult

# Judge0 CE-дің әдепкі (classic) language_id мәндері. Нақты мәндер Judge0
# инстансыңыздың нұсқасына байланысты өзгеруі мүмкін — растау үшін
# `GET {JUDGE0_URL}/languages` шақырыңыз.
_LANGUAGE_IDS: dict[ProgrammingLanguage, int] = {
    ProgrammingLanguage.PYTHON: 71,  # Python 3.8.1
    ProgrammingLanguage.JAVASCRIPT: 63,  # JavaScript (Node.js 12.14.0)
    ProgrammingLanguage.CPP: 54,  # C++ (GCC 9.2.0)
    ProgrammingLanguage.JAVA: 62,  # Java (OpenJDK 13.0.1)
    ProgrammingLanguage.CSHARP: 51,  # C# (Mono 6.6.0.161)
}

# Judge0 ішкі статус ID-лары → жоба статустары
_ACCEPTED = 3
_WRONG_ANSWER = 4
_TLE = 5
_COMPILE_ERROR = 6
# 7..12 аралығы — әртүрлі runtime қателер (SIGSEGV, SIGFPE, т.б.)


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def _unb64(text: str | None) -> str:
    if not text:
        return ""
    try:
        return base64.b64decode(text).decode("utf-8", errors="replace")
    except Exception:
        return text


def _submit(language_id: int, source_code: str, stdin: str = "", expected_output: str | None = None) -> dict | None:
    payload = {
        "source_code": _b64(source_code),
        "language_id": language_id,
        "stdin": _b64(stdin),
        "cpu_time_limit": settings.CODE_EXECUTION_TIMEOUT_SECONDS,
        "memory_limit": settings.CODE_EXECUTION_MEMORY_MB * 1024,
    }
    if expected_output is not None:
        payload["expected_output"] = _b64(expected_output)

    headers = {}
    if settings.JUDGE0_API_KEY:
        headers["X-Auth-Token"] = settings.JUDGE0_API_KEY

    try:
        with httpx.Client(timeout=settings.CODE_EXECUTION_TIMEOUT_SECONDS + 10) as client:
            resp = client.post(
                f"{settings.JUDGE0_URL}/submissions",
                params={"base64_encoded": "true", "wait": "true"},
                json=payload,
                headers=headers,
            )
            resp.raise_for_status()
            return resp.json()
    except httpx.HTTPError:
        return None


def _infra_unavailable_report() -> RunReport:
    report = RunReport()
    report.infra_error = True
    report.error_message = (
        f"Judge0 қызметіне қосылу мүмкін болмады ({settings.JUDGE0_URL}). Judge0 docker-compose "
        "арқылы іске қосылғанына және JUDGE0_URL дұрыс екеніне көз жеткізіңіз, немесе .env "
        "файлында CODE_EXECUTION_BACKEND=subprocess/docker етіп ауыстырыңыз."
    )
    return report


def execute_task(language: ProgrammingLanguage, code: str, tests: list) -> RunReport:
    report = RunReport()
    language_id = _LANGUAGE_IDS.get(language)
    if language_id is None:
        report.infra_error = True
        report.error_message = f"'{language.value}' тілі Judge0 backend-інде конфигурацияланбаған."
        return report

    total_ms = 0
    outputs: list[str] = []

    for test in tests:
        # Бұл жоба функция-негізді тестілеу стилін қолданады (мыс. `solve(2, 3)`),
        # сондықтан Judge0-ге stdin арқылы емес, кодтың соңына "print(expr)"
        # қосып жібереміз (subprocess/docker backend-дерімен бірдей логика).
        stdin = ""
        if language == ProgrammingLanguage.PYTHON:
            full_code = code + f"\n\nprint({test.input})\n"
        elif language == ProgrammingLanguage.JAVASCRIPT:
            full_code = code + f"\n\nconsole.log({test.input});\n"
        else:
            # C++/Java/C# — өз main() функциясы бар толық бағдарлама; тест
            # кірісі stdin арқылы беріледі (олимпиадалық стиль).
            full_code = code
            stdin = test.input if test.input.endswith("\n") else test.input + "\n"

        result = _submit(language_id, full_code, stdin=stdin, expected_output=test.expected_output)
        if result is None:
            return _infra_unavailable_report()

        status_id = result.get("status", {}).get("id", 13)
        stdout = _unb64(result.get("stdout"))
        stderr = _unb64(result.get("stderr")) or _unb64(result.get("compile_output"))
        time_sec = result.get("time")
        total_ms += int(float(time_sec) * 1000) if time_sec else 0

        actual = stdout.strip()
        passed = status_id == _ACCEPTED

        report.test_results.append(
            SingleTestResult(
                test_id=test.id,
                input=test.input,
                expected_output=test.expected_output,
                actual_output=actual if status_id not in (_TLE, _COMPILE_ERROR) else f"[Judge0] {stderr[:300]}",
                passed=passed,
            )
        )
        outputs.append(f">>> {test.input}\n{actual or stderr}")

        if status_id == _COMPILE_ERROR:
            report.compile_error = True
            report.error_message = stderr[:2000]
            break
        if status_id == _TLE:
            report.timed_out = True
            report.error_message = "Орындау уақыты аяқталды (Judge0 TLE)"
            break
        if status_id not in (_ACCEPTED, _WRONG_ANSWER) and report.error_message is None:
            report.error_message = (stderr or result.get("status", {}).get("description", "Белгісіз қате"))[:2000]

    report.console_output = "\n".join(outputs)
    report.execution_time_ms = total_ms
    return report


def execute_custom(language: ProgrammingLanguage, code: str, stdin: str) -> CustomRunResult:
    result = CustomRunResult()
    language_id = _LANGUAGE_IDS.get(language)
    if language_id is None:
        result.infra_error = True
        result.stderr = f"'{language.value}' тілі Judge0 backend-інде конфигурацияланбаған."
        return result

    response = _submit(language_id, code, stdin=stdin)
    if response is None:
        result.infra_error = True
        result.stderr = f"Judge0 қызметіне қосылу мүмкін болмады ({settings.JUDGE0_URL})."
        return result

    status_id = response.get("status", {}).get("id", 13)
    result.stdout = _unb64(response.get("stdout"))
    result.stderr = _unb64(response.get("stderr")) or _unb64(response.get("compile_output"))
    result.compile_error = status_id == _COMPILE_ERROR
    result.timed_out = status_id == _TLE
    time_sec = response.get("time")
    result.execution_time_ms = int(float(time_sec) * 1000) if time_sec else 0
    return result
