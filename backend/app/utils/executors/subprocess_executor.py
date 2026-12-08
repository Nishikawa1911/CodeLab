"""
"subprocess" backend — кодты хост жүйеде (сервер процесінің өзінде) тікелей
subprocess арқылы орындайды.

МАҢЫЗДЫ ЕСКЕРТПЕ (қауіпсіздік туралы):
    Бұл backend студенттің кодын шынайы sandbox-сыз (Docker/Judge0-сыз)
    орындайды — тек уақыт лимиті (timeout) және, Linux/macOS үшін,
    `resource` модулі арқылы CPU/жады лимиттері қолданылады. Windows-та
    `resource` модулі жоқ болғандықтан тек timeout қорғанысы қалады.

    Бұл backend ТЕК демонстрация/оқу ортасы үшін (мыс. студенттің өз
    компьютерінде, Docker Desktop орнатылмаған кезде) әдепкі ретінде
    қолданылады. Production-да `CODE_EXECUTION_BACKEND=docker` немесе
    `=judge0` қолдану ЖОҒАРЫ ҰСЫНЫЛАДЫ — төмендегі `docker_executor.py`
    және `judge0_executor.py` файлдарын қараңыз.
"""
from __future__ import annotations

import functools
import os
import platform
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from app.core.config import settings
from app.models.enums import ProgrammingLanguage
from app.utils.executors.base import CustomRunResult, RunReport, SingleTestResult

TIMEOUT = settings.CODE_EXECUTION_TIMEOUT_SECONDS
_IS_POSIX = platform.system() in ("Linux", "Darwin")


# Node.js-тің V8 қозғалтқышы (pointer-compression cage үшін) кішкентай
# скрипт үшін де алдын ала үлкен виртуалды адрес кеңістігін (virtual address
# space) резервтейді — бұл нақты қолданылатын физикалық жадыдан (RSS) мүлде
# бөлек, бірақ RLIMIT_AS дәл осы резервтелген кеңістікті шектейді. Сондықтан
# Python үшін конфигурацияланған (әдетте 256 МБ) лимитті Node-ге тікелей
# қолдансақ, V8 тіпті іске қосыла алмай "Fatal process out of memory: Failed
# to reserve virtual memory for CodeRange" қатесімен бірден құлайды — бұл
# студенттің кодына қатысы жоқ, таза инфрақұрылымдық шектеу қатесі. Сондықтан
# Node үшін айтарлықтай үлкенірек (бірақ сервер үшін де қауіпсіз) лимит
# қолданылады.
_NODE_MIN_MEMORY_MB = 1536


@functools.lru_cache(maxsize=1)
def _runner_ids() -> tuple[int, int] | None:
    """
    Сервер root ретінде жұмыс істесе және CODE_EXECUTION_RUN_AS_USER берілсе,
    студент коды сол артықшылықсыз пайдаланушы атынан орындалады: ол сервердің
    файлдарын өзгерте алмайды және сервер процесінің айнымалыларын
    (/proc/<pid>/environ) оқи алмайды.
    """
    name = settings.CODE_EXECUTION_RUN_AS_USER
    if not name or not _IS_POSIX or os.geteuid() != 0:
        return None
    import pwd

    entry = pwd.getpwnam(name)
    return entry.pw_uid, entry.pw_gid


def _prepare_workdir(workdir: Path) -> None:
    """Уақытша бумаға орындаушы пайдаланушының жазу құқығын беру."""
    ids = _runner_ids()
    if ids:
        os.chown(workdir, *ids)


def _sandbox_env(cwd: Path) -> dict[str, str]:
    """
    Студент кодына сервердің құпия айнымалылары (DATABASE_URL, JWT_SECRET_KEY,
    AI_API_KEY, ...) берілмейді — тек ең қажетті айнымалылар.
    """
    env = {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "PYTHONIOENCODING": "utf-8",
        "HOME": str(cwd),
        "TMPDIR": str(cwd),
    }
    if os.name == "nt":  # Windows-та интерпретаторлар үшін қажетті жүйелік айнымалылар
        for key in ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP"):
            if key in os.environ:
                env[key] = os.environ[key]
    return env


def _preexec_limits(memory_mb: int | None = None, cpu_seconds: int | None = None):
    """
    POSIX жүйелерде (Linux/macOS) баланы жады/процесс санымен шектейтін
    preexec_fn. Windows-та қолданылмайды (subprocess.run оны тек POSIX-те
    шақырады).
    """
    import resource  # POSIX-те ғана бар, сондықтан функция ішінде импорттаймыз

    mem_bytes = (memory_mb or settings.CODE_EXECUTION_MEMORY_MB) * 1024 * 1024
    try:
        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
        resource.setrlimit(resource.RLIMIT_NPROC, (settings.CODE_EXECUTION_PIDS_LIMIT, settings.CODE_EXECUTION_PIDS_LIMIT))
        cpu = cpu_seconds or TIMEOUT
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    except (ValueError, OSError):
        pass  # Кейбір контейнерлік/шектелген орталарда rlimit орнату мүмкін болмауы ықтимал

    ids = _runner_ids()
    if ids:
        uid, gid = ids
        os.setgroups([])
        os.setgid(gid)
        os.setuid(uid)


def _run(
    cmd: list[str],
    cwd: Path,
    stdin_data: str | None = None,
    timeout: int = TIMEOUT,
    memory_mb: int | None = None,
    cpu_seconds: int | None = None,
):
    start = time.perf_counter()
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            input=stdin_data,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=_sandbox_env(cwd),
            timeout=timeout,
            preexec_fn=(lambda: _preexec_limits(memory_mb, cpu_seconds)) if _IS_POSIX else None,
        )
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return result.returncode == 0, result.stdout, result.stderr, False, elapsed_ms
    except subprocess.TimeoutExpired as exc:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        out, err = (x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "") for x in (exc.stdout, exc.stderr))
        return False, out, err + "\nОрындау уақыты аяқталды (timeout)", True, elapsed_ms
    except FileNotFoundError:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return False, "", "Сервер ортасында тиісті компилятор/интерпретатор орнатылмаған", False, elapsed_ms


_RUNNER_CMDS: dict[ProgrammingLanguage, tuple[str, str]] = {
    ProgrammingLanguage.PYTHON: ("python3" if shutil.which("python3") else "python", "solution.py"),
    ProgrammingLanguage.JAVASCRIPT: ("node", "solution.js"),
}
_PER_TEST_LANGUAGES = {ProgrammingLanguage.PYTHON, ProgrammingLanguage.JAVASCRIPT}


def _write_per_test_script(language: ProgrammingLanguage, code: str, expression: str, workdir: Path) -> Path:
    if language == ProgrammingLanguage.PYTHON:
        path = workdir / "solution.py"
        path.write_text(code + f"\n\nprint({expression})\n", encoding="utf-8")
    else:
        path = workdir / "solution.js"
        path.write_text(code + f"\n\nconsole.log({expression});\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Компиляцияланатын тілдер (C++, Java, C#)
#
# Бұл тілдерде тест «функция шақыру» емес, классикалық олимпиадалық стильде
# жазылады: тест `input` өрісі бағдарламаның stdin-іне беріледі, ал
# бағдарламаның stdout-ы `expected_output`-пен салыстырылады. Код бір рет
# компиляцияланады, содан кейін әр тест үшін бөлек іске қосылады.
# ---------------------------------------------------------------------------
_COMPILED_LANGUAGES = {ProgrammingLanguage.CPP, ProgrammingLanguage.JAVA, ProgrammingLanguage.CSHARP}
_COMPILE_TIMEOUT = max(TIMEOUT, 30)
# JVM және Mono да (Node сияқты) іске қосылғанда үлкен виртуалды адрес
# кеңістігін резервтейді, сондықтан RLIMIT_AS лимиті олар үшін үлкенірек.
_VM_MIN_MEMORY_MB = 2048
# JVM әдепкіде ~1 ГБ «compressed class space» резервтейді — оны кішірейтеміз,
# әйтпесе RLIMIT_AS аясында JVM мүлде іске қосылмайды.
_JVM_OPTS = ("-Xmx256m", "-XX:CompressedClassSpaceSize=64m", "-XX:ReservedCodeCacheSize=64m", "-XX:+UseSerialGC")


def _csharp_toolchain() -> tuple[list[str], list[str]] | None:
    """C# үшін қолжетімді компилятор: Mono (mcs + mono) немесе csc."""
    if shutil.which("mcs") and shutil.which("mono"):
        return ["mcs", "-out:main.exe", "Program.cs"], ["mono", "main.exe"]
    if shutil.which("csc") and shutil.which("mono"):
        return ["csc", "-nologo", "-out:main.exe", "Program.cs"], ["mono", "main.exe"]
    return None


def _toolchain(language: ProgrammingLanguage) -> tuple[str, list[str], list[str]] | None:
    """(бастапқы файл аты, компиляция командасы, іске қосу командасы) немесе None."""
    if language == ProgrammingLanguage.CPP:
        if shutil.which("g++"):
            return "main.cpp", ["g++", "-std=c++17", "-O2", "-o", "main", "main.cpp"], ["./main"]
        return None
    if language == ProgrammingLanguage.JAVA:
        if shutil.which("javac") and shutil.which("java"):
            return (
                "Main.java",
                ["javac", *(f"-J{o}" for o in _JVM_OPTS), "-encoding", "UTF-8", "Main.java"],
                ["java", *_JVM_OPTS, "-Xss64m", "-Dfile.encoding=UTF-8", "-cp", ".", "Main"],
            )
        return None
    if language == ProgrammingLanguage.CSHARP:
        tc = _csharp_toolchain()
        return ("Program.cs", tc[0], tc[1]) if tc else None
    return None


def _memory_for(language: ProgrammingLanguage) -> int | None:
    if language == ProgrammingLanguage.JAVASCRIPT:
        return _NODE_MIN_MEMORY_MB
    if language in (ProgrammingLanguage.JAVA, ProgrammingLanguage.CSHARP):
        return max(_VM_MIN_MEMORY_MB, settings.CODE_EXECUTION_MEMORY_MB)
    return None


def _normalize(text: str) -> str:
    """Жол соңындағы бос орындар мен Windows жол аяқталуын (\\r\\n) елемейміз."""
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").strip().split("\n"))


def _compile(language: ProgrammingLanguage, code: str, workdir: Path):
    """
    Кодты компиляциялайды. Қайтарады: (run_cmd, None) — сәтті болса;
    (None, (қате мәтіні, infra_error)) — сәтсіз болса.
    """
    tc = _toolchain(language)
    if tc is None:
        return None, (f"'{language.value}' тілінің компиляторы серверде орнатылмаған.", True)
    filename, compile_cmd, run_cmd = tc
    (workdir / filename).write_text(code, encoding="utf-8")
    ok, stdout, stderr, timed_out, _ = _run(
        compile_cmd, workdir, timeout=_COMPILE_TIMEOUT, memory_mb=_memory_for(language), cpu_seconds=_COMPILE_TIMEOUT
    )
    if not ok:
        msg = (stderr or stdout).strip() or "Компиляция қатесі"
        if timed_out:
            msg = "Компиляция уақыты аяқталды"
        return None, (msg[:3000], False)
    return run_cmd, None


def _execute_compiled_task(language: ProgrammingLanguage, code: str, tests: list) -> RunReport:
    report = RunReport()
    total_ms = 0
    with tempfile.TemporaryDirectory(prefix="codelab_run_") as tmp:
        workdir = Path(tmp)
        _prepare_workdir(workdir)
        run_cmd, err = _compile(language, code, workdir)
        if err is not None:
            message, infra = err
            report.error_message = message
            if infra:
                report.infra_error = True
            else:
                report.compile_error = True
                report.console_output = message
            return report

        outputs: list[str] = []
        for test in tests:
            stdin_data = test.input if test.input.endswith("\n") else test.input + "\n"
            success, stdout, stderr, timed_out, elapsed_ms = _run(
                run_cmd, workdir, stdin_data=stdin_data, memory_mb=_memory_for(language)
            )
            total_ms += elapsed_ms
            actual = _normalize(stdout) if success else ""
            passed = success and actual == _normalize(test.expected_output)
            report.test_results.append(
                SingleTestResult(
                    test_id=test.id,
                    input=test.input,
                    expected_output=test.expected_output,
                    actual_output=actual if success else f"[Қате] {stderr.strip()[:500]}",
                    passed=passed,
                )
            )
            outputs.append(f">>> {test.input.strip()}\n{actual if success else stderr.strip()}")
            if timed_out:
                report.timed_out = True
                report.error_message = stderr.strip()[:2000]
                break
            if not success and report.error_message is None:
                report.error_message = stderr.strip()[:2000] or "Бағдарлама нөлдік емес кодпен аяқталды"
        report.console_output = "\n".join(outputs)
    report.execution_time_ms = total_ms
    return report


def _execute_compiled_custom(language: ProgrammingLanguage, code: str, stdin: str) -> CustomRunResult:
    result = CustomRunResult()
    with tempfile.TemporaryDirectory(prefix="codelab_custom_") as tmp:
        workdir = Path(tmp)
        _prepare_workdir(workdir)
        run_cmd, err = _compile(language, code, workdir)
        if err is not None:
            message, infra = err
            result.stderr = message
            result.infra_error = infra
            result.compile_error = not infra
            return result
        success, stdout, stderr, timed_out, elapsed_ms = _run(
            run_cmd, workdir, stdin_data=stdin, memory_mb=_memory_for(language)
        )
    result.stdout = stdout
    result.stderr = "" if success else (stderr or "Бағдарлама нөлдік емес кодпен аяқталды")
    result.timed_out = timed_out
    result.execution_time_ms = elapsed_ms
    return result


def execute_task(language: ProgrammingLanguage, code: str, tests: list) -> RunReport:
    if language in _COMPILED_LANGUAGES:
        return _execute_compiled_task(language, code, tests)

    report = RunReport()
    interpreter, _ = _RUNNER_CMDS.get(language, (None, None))

    if language not in _PER_TEST_LANGUAGES:
        report.infra_error = True
        report.error_message = f"'{language.value}' тілі үшін 'subprocess' backend-те қолдау жоқ."
        return report

    if interpreter is None or shutil.which(interpreter) is None:
        report.infra_error = True
        report.error_message = f"'{language.value}' тілі үшін орындау ортасы серверде қолжетімсіз."
        return report

    memory_mb = _NODE_MIN_MEMORY_MB if language == ProgrammingLanguage.JAVASCRIPT else None
    total_ms = 0
    with tempfile.TemporaryDirectory(prefix="codelab_run_") as tmp:
        workdir = Path(tmp)
        _prepare_workdir(workdir)
        outputs: list[str] = []
        for test in tests:
            script = _write_per_test_script(language, code, test.input, workdir)
            success, stdout, stderr, timed_out, elapsed_ms = _run([interpreter, str(script)], workdir, memory_mb=memory_mb)
            total_ms += elapsed_ms
            actual = stdout.strip() if success else ""
            passed = success and actual == test.expected_output.strip()

            report.test_results.append(
                SingleTestResult(
                    test_id=test.id,
                    input=test.input,
                    expected_output=test.expected_output,
                    actual_output=actual if success else f"[Қате] {stderr.strip()[:500]}",
                    passed=passed,
                )
            )
            outputs.append(f">>> {test.input}\n{actual if success else stderr.strip()}")

            if timed_out:
                report.timed_out = True
                report.error_message = stderr.strip()[:2000]
                break
            if not success and report.error_message is None:
                report.error_message = stderr.strip()[:2000] or "Белгісіз орындау қатесі"

        report.console_output = "\n".join(outputs)
    report.execution_time_ms = total_ms
    return report


def execute_custom(language: ProgrammingLanguage, code: str, stdin: str) -> CustomRunResult:
    """Тапсырмаға байланыссыз, еркін stdin-мен жай орындау (Input өрісі үшін)."""
    if language in _COMPILED_LANGUAGES:
        return _execute_compiled_custom(language, code, stdin)

    result = CustomRunResult()
    interpreter, filename = _RUNNER_CMDS.get(language, (None, None))

    if interpreter is None or shutil.which(interpreter) is None:
        result.infra_error = True
        result.stderr = f"'{language.value}' тілі үшін орындау ортасы серверде қолжетімсіз."
        return result

    memory_mb = _NODE_MIN_MEMORY_MB if language == ProgrammingLanguage.JAVASCRIPT else None
    with tempfile.TemporaryDirectory(prefix="codelab_custom_") as tmp:
        workdir = Path(tmp)
        _prepare_workdir(workdir)
        script = workdir / filename
        script.write_text(code, encoding="utf-8")
        success, stdout, stderr, timed_out, elapsed_ms = _run([interpreter, str(script)], workdir, stdin_data=stdin, memory_mb=memory_mb)

    result.stdout = stdout
    result.stderr = "" if success else stderr
    result.timed_out = timed_out
    result.execution_time_ms = elapsed_ms
    return result
