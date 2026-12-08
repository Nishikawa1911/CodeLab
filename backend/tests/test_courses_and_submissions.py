"""Курс → сабақ → тапсырма → жіберу (submission) толық сценарийінің тесттері."""
import uuid

from fastapi.testclient import TestClient

API = "/api/v1"


def _register(client: TestClient, role: str) -> str:
    email = f"test_{role}_{uuid.uuid4().hex[:10]}@edu.kz"
    resp = client.post(
        f"{API}/auth/register",
        json={"first_name": "Test", "last_name": role.capitalize(), "email": email, "password": "password123", "role": role},
    )
    assert resp.status_code == 201
    return resp.json()["data"]["tokens"]["access_token"]


def test_full_course_lesson_task_submission_flow(client: TestClient):
    teacher_token = _register(client, "teacher")
    student_token = _register(client, "student")
    teacher_headers = {"Authorization": f"Bearer {teacher_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    # 1) Оқытушы курс құрады
    course_resp = client.post(
        f"{API}/courses",
        headers=teacher_headers,
        json={"title": "Test курсы", "description": "Сипаттама", "language": "python", "category": "Backend"},
    )
    assert course_resp.status_code == 201
    course_id = course_resp.json()["data"]["id"]

    # 2) Оқытушы сабақ құрады
    lesson_resp = client.post(
        f"{API}/lessons",
        headers=teacher_headers,
        json={"course_id": course_id, "title": "Test сабағы", "order": 1},
    )
    assert lesson_resp.status_code == 201
    lesson_id = lesson_resp.json()["data"]["id"]

    # 3) Оқытушы тапсырма құрады (бір ашық, бір жасырын тест)
    task_resp = client.post(
        f"{API}/tasks",
        headers=teacher_headers,
        json={
            "lesson_id": lesson_id,
            "title": "Қосынды",
            "description": "solve(a, b) жаз",
            "starter_code": {"python": "def solve(a, b):\n    pass"},
            "tests": [
                {"input": "solve(2, 3)", "expected_output": "5", "is_hidden": False},
                {"input": "solve(1, 1)", "expected_output": "2", "is_hidden": True},
            ],
        },
    )
    assert task_resp.status_code == 201
    task_id = task_resp.json()["data"]["id"]

    # 4) Студент курсқа тіркеледі
    enroll_resp = client.post(f"{API}/courses/{course_id}/enroll", headers=student_headers)
    assert enroll_resp.status_code == 200

    # 5) Студент тапсырманы ашады — жасырын тесттің жауабы көрінбеу керек
    task_detail = client.get(f"{API}/tasks/{task_id}", headers=student_headers).json()["data"]
    hidden_test = next(t for t in task_detail["tests"] if t["is_hidden"])
    assert hidden_test["expected_output"] is None

    # 6) Студент қате код жібереді ("Орындау")
    run_resp = client.post(
        f"{API}/submissions",
        headers=student_headers,
        json={"task_id": task_id, "language": "python", "code": "def solve(a, b):\n    pass", "is_final": False},
    )
    assert run_resp.status_code == 201
    assert run_resp.json()["data"]["status"] == "wrong_answer"

    # 7) Студент дұрыс код жібереді ("Тапсыру")
    submit_resp = client.post(
        f"{API}/submissions",
        headers=student_headers,
        json={"task_id": task_id, "language": "python", "code": "def solve(a, b):\n    return a + b", "is_final": True},
    )
    assert submit_resp.status_code == 201
    submit_data = submit_resp.json()["data"]
    assert submit_data["status"] == "accepted"
    assert submit_data["score"] > 0
    assert all(t["passed"] for t in submit_data["test_results"])

    # 8) Прогресс жаңартылуы керек
    progress = client.get(f"{API}/progress", headers=student_headers).json()["data"]
    assert progress["completed_tasks"] >= 1
    assert progress["total_points"] >= submit_data["score"]

    # 9) Runtime error статусы дұрыс анықталуы керек (студент коды exception тастайды)
    error_resp = client.post(
        f"{API}/submissions",
        headers=student_headers,
        json={
            "task_id": task_id,
            "language": "python",
            "code": "def solve(a, b):\n    raise ValueError('boom')",
            "is_final": False,
        },
    )
    assert error_resp.status_code == 201
    assert error_resp.json()["data"]["status"] == "runtime_error"

    # 10) "Input" арқылы еркін орындау (submission жасалмайды, тек нәтиже қайтарады)
    execute_resp = client.post(
        f"{API}/submissions/execute",
        headers=student_headers,
        json={"language": "python", "code": "name = input()\nprint(f'Сәлем, {name}!')", "stdin": "Алем"},
    )
    assert execute_resp.status_code == 200
    execute_data = execute_resp.json()["data"]
    assert execute_data["stdout"].strip() == "Сәлем, Алем!"
    assert execute_data["success"] is True
    assert execute_data["execution_time_ms"] >= 0


def test_student_cannot_create_course(client: TestClient):
    student_token = _register(client, "student")
    resp = client.post(
        f"{API}/courses",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"title": "Hack", "language": "python"},
    )
    assert resp.status_code == 403
    assert resp.json()["error"]["code"] == "FORBIDDEN"


def test_get_nonexistent_course_returns_404(client: TestClient):
    student_token = _register(client, "student")
    resp = client.get(
        f"{API}/courses/00000000-0000-0000-0000-000000000000",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "NOT_FOUND"
