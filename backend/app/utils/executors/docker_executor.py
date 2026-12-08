"""
"docker" backend — студенттің кодын әр submission үшін бөлек, оқшауланған,
желісіз, ресурс-лимитті Docker контейнерінде орындайды.

Бұл модуль `docker` Python SDK (``pip install docker``, PyPI атауы
"docker", GitHub: docker/docker-py) арқылы хост машинадағы Docker daemon-мен
сөйлеседі. Негізгі идея (Docker-out-of-Docker паттерні):

    FastAPI backend (host-те немесе өз контейнерінде)
        │  docker-py SDK арқылы (unix socket /var/run/docker.sock немесе
        │  TCP npipe арқылы, Windows-та Docker Desktop осыны автоматты
        │  қамтамасыз етеді)
        ▼
    Docker daemon
        │  жаңа, уақытша контейнер жасайды (codelab-python-runner image)
        ▼
    Sandbox контейнер (желісіз, RAM/CPU/PID лимитті, оқуға ғана арналған ФЖ)
        │  студенттің кодын орындайды, stdout/stderr қайтарады
        ▼
    Контейнер жойылады (--rm баламасы), нәтиже Submission-ға сақталады

Егер backend-тің өзі Docker контейнерінде жұмыс істесе (`docker-compose up`),
оған хост Docker daemon-ге қолжетімділік беру үшін `docker-compose.yml`
файлында `/var/run/docker.sock` томын міндетті түрде bind-mount ету керек
(`docker/README.md` файлында толық түсіндірілген).

Егер `docker` пакеті орнатылмаған немесе Docker daemon қолжетімсіз болса —
бұл backend "инфра қатесі" ретінде хабарлайды (студенттің кодына қатысы жоқ),
ал жүйе `CODE_EXECUTION_BACKEND=subprocess`-ке ауысуды ұсынады.
"""
from __future__ import annotations

import tempfile
import time
import uuid
from pathlib import Path

from app.core.config import settings
from app.models.enums import ProgrammingLanguage
from app.utils.executors.base import CustomRunResult, RunReport, SingleTestResult

try:
    import docker
    from docker.errors import DockerException

    _DOCKER_AVAILABLE = True
except ImportError:  # `docker` пакеті орнатылмаған
    _DOCKER_AVAILABLE = False

TIMEOUT = settings.CODE_EXECUTION_TIMEOUT_SECONDS

_IMAGES: dict[ProgrammingLanguage, str] = {
    ProgrammingLanguage.PYTHON: settings.DOCKER_PYTHON_IMAGE,
    ProgrammingLanguage.JAVASCRIPT: settings.DOCKER_JAVASCRIPT_IMAGE,
}
_INTERPRETER: dict[ProgrammingLanguage, str] = {
    ProgrammingLanguage.PYTHON: "python3",
    ProgrammingLanguage.JAVASCRIPT: "node",
}

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = docker.from_env()
    return _client


def _run_in_container(image: str, shell_cmd: str, workdir: Path, timeout: int = TIMEOUT):
    """
    Бір рет уақытша контейнер іске қосып, нәтижесін қайтарады.

    Қайтарады: (success, stdout, stderr, timed_out, infra_error, elapsed_ms)
    """
    start = time.perf_counter()
    client = _get_client()
    container = None
    try:
        container = client.containers.run(
            image=image,
            command=["sh", "-c", shell_cmd],
            working_dir="/sandbox",
            volumes={str(workdir.resolve()): {"bind": "/sandbox", "mode": "ro"}},
            tmpfs={"/tmp": f"size={settings.CODE_EXECUTION_MEMORY_MB}m"},
            network_disabled=True,  # желіге қолжетімділік толық жабық
            mem_limit=f"{settings.CODE_EXECUTION_MEMORY_MB}m",
            nano_cpus=int(settings.CODE_EXECUTION_CPU_LIMIT * 1_000_000_000),  # CPU квотасы
            pids_limit=settings.CODE_EXECUTION_PIDS_LIMIT,  # fork-bomb қорғанысы
            security_opt=["no-new-privileges"],
            cap_drop=["ALL"],
            read_only=True,  # контейнердің түбір ФЖ-і тек оқу үшін
            user="1000:1000",  # root емес пайдаланушы (image-де дайындалған)
            detach=True,
        )
    except DockerException as exc:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return False, "", f"Docker sandbox қолжетімсіз: {exc}", False, True, elapsed_ms

    timed_out = False
    try:
        result = container.wait(timeout=timeout)
        exit_code = result.get("StatusCode", 1)
    except Exception:
        timed_out = True
        exit_code = 1
        try:
            container.kill()
        except DockerException:
            pass

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    try:
        stdout = container.logs(stdout=True, stderr=False).decode("utf-8", errors="replace")
        stderr = container.logs(stdout=False, stderr=True).decode("utf-8", errors="replace")
    except DockerException:
        stdout, stderr = "", ""
    finally:
        try:
            container.remove(force=True)
        except DockerException:
            pass

    if timed_out:
        stderr = (stderr + "\nОрындау уақыты аяқталды (timeout) — контейнер тоқтатылды.").strip()

    return exit_code == 0, stdout, stderr, timed_out, False, elapsed_ms


_PER_TEST_LANGUAGES = {ProgrammingLanguage.PYTHON, ProgrammingLanguage.JAVASCRIPT}


def _infra_unavailable_report() -> RunReport:
    report = RunReport()
    report.infra_error = True
    report.error_message = (
        "Docker sandbox қолжетімсіз: 'docker' Python пакеті орнатылмаған немесе Docker daemon "
        "іске қосылмаған. `pip install docker` орнатыңыз және Docker Desktop/daemon-ды іске қосыңыз, "
        "немесе .env файлында CODE_EXECUTION_BACKEND=subprocess етіп ауыстырыңыз."
    )
    return report


def execute_task(language: ProgrammingLanguage, code: str, tests: list) -> RunReport:
    report = RunReport()

    if not _DOCKER_AVAILABLE:
        return _infra_unavailable_report()

    image = _IMAGES.get(language)
    interpreter = _INTERPRETER.get(language)
    if image is None or language not in _PER_TEST_LANGUAGES:
        report.infra_error = True
        report.error_message = f"'{language.value}' тілі үшін Docker sandbox image конфигурацияланбаған."
        return report

    total_ms = 0
    with tempfile.TemporaryDirectory(prefix="codelab_docker_") as tmp:
        workdir = Path(tmp)
        filename = "solution.py" if language == ProgrammingLanguage.PYTHON else "solution.js"
        outputs: list[str] = []

        for test in tests:
            if language == ProgrammingLanguage.PYTHON:
                (workdir / filename).write_text(code + f"\n\nprint({test.input})\n", encoding="utf-8")
            else:
                (workdir / filename).write_text(code + f"\n\nconsole.log({test.input});\n", encoding="utf-8")

            success, stdout, stderr, timed_out, infra_error, elapsed_ms = _run_in_container(
                image, f"{interpreter} /sandbox/{filename}", workdir
            )
            total_ms += elapsed_ms

            if infra_error:
                return _infra_unavailable_report()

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
    result = CustomRunResult()
    if not _DOCKER_AVAILABLE:
        result.infra_error = True
        result.stderr = "Docker sandbox қолжетімсіз (docker пакеті/daemon жоқ)."
        return result

    image = _IMAGES.get(language)
    interpreter = _INTERPRETER.get(language)
    if image is None:
        result.infra_error = True
        result.stderr = f"'{language.value}' тілі үшін Docker sandbox image конфигурацияланбаған."
        return result

    filename = "solution.py" if language == ProgrammingLanguage.PYTHON else "solution.js"
    with tempfile.TemporaryDirectory(prefix="codelab_docker_custom_") as tmp:
        workdir = Path(tmp)
        (workdir / filename).write_text(code, encoding="utf-8")
        (workdir / "stdin.txt").write_text(stdin, encoding="utf-8")

        success, stdout, stderr, timed_out, infra_error, elapsed_ms = _run_in_container(
            image, f"{interpreter} /sandbox/{filename} < /sandbox/stdin.txt", workdir
        )

    if infra_error:
        result.infra_error = True
        result.stderr = stderr
        return result

    result.stdout = stdout
    result.stderr = "" if success else stderr
    result.timed_out = timed_out
    result.execution_time_ms = elapsed_ms
    return result
