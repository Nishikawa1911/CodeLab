"""Оқытушы кабинеті: студенттер тізімі (roster) + қолмен бағалау тесттері."""
import uuid

from fastapi.testclient import TestClient

API = "/api/v1"


def _register(client: TestClient, role: str) -> tuple[str, str]:
    email = f"grade_{role}_{uuid.uuid4().hex[:10]}@edu.kz"
    resp = client.post(
        f"{API}/auth/register",
        json={"first_name": "Grade", "last_name": role.capitalize(), "email": email, "password": "password123", "role": role},
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    return data["tokens"]["access_token"], data["user"]["id"]


def _setup_course_lesson_task(client: TestClient, teacher_headers: dict):
    course_resp = client.post(
        f"{API}/courses",
        headers=teacher_headers,
        json={"title": "Grading курсы", "description": "д", "language": "python", "category": "Backend"},
    )
    course_id = course_resp.json()["data"]["id"]
    lesson_resp = client.post(
        f"{API}/lessons",
        headers=teacher_headers,
        json={"course_id": course_id, "title": "сабақ", "order": 1},
    )
    lesson_id = lesson_resp.json()["data"]["id"]
    task_resp = client.post(
        f"{API}/tasks",
        headers=teacher_headers,
        json={
            "lesson_id": lesson_id,
            "title": "Қосынды",
            "description": "solve(a, b) жаз",
            "starter_code": {"python": "def solve(a, b):\n    pass"},
            "tests": [{"input": "solve(2, 3)", "expected_output": "5", "is_hidden": False}],
        },
    )
    task_id = task_resp.json()["data"]["id"]
    return course_id, task_id


def test_course_students_roster(client: TestClient):
    teacher_token, _ = _register(client, "teacher")
    student_token, student_id = _register(client, "student")
    teacher_headers = {"Authorization": f"Bearer {teacher_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    course_id, task_id = _setup_course_lesson_task(client, teacher_headers)

    client.post(f"{API}/courses/{course_id}/enroll", headers=student_headers)
    client.post(
        f"{API}/submissions",
        headers=student_headers,
        json={"task_id": task_id, "language": "python", "code": "def solve(a, b):\n    return a + b", "is_final": True},
    )

    resp = client.get(f"{API}/courses/{course_id}/students", headers=teacher_headers)
    assert resp.status_code == 200
    roster = resp.json()["data"]
    assert len(roster) == 1
    assert roster[0]["student_id"] == student_id
    assert roster[0]["completed_tasks"] == 1
    assert roster[0]["total_score"] > 0


def test_course_students_roster_forbidden_for_other_teacher(client: TestClient):
    teacher_token, _ = _register(client, "teacher")
    other_teacher_token, _ = _register(client, "teacher")
    teacher_headers = {"Authorization": f"Bearer {teacher_token}"}
    other_headers = {"Authorization": f"Bearer {other_teacher_token}"}

    course_id, _ = _setup_course_lesson_task(client, teacher_headers)

    resp = client.get(f"{API}/courses/{course_id}/students", headers=other_headers)
    assert resp.status_code == 403


def test_grade_submission(client: TestClient):
    teacher_token, _ = _register(client, "teacher")
    student_token, _ = _register(client, "student")
    teacher_headers = {"Authorization": f"Bearer {teacher_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    course_id, task_id = _setup_course_lesson_task(client, teacher_headers)
    client.post(f"{API}/courses/{course_id}/enroll", headers=student_headers)

    submit_resp = client.post(
        f"{API}/submissions",
        headers=student_headers,
        json={"task_id": task_id, "language": "python", "code": "def solve(a, b):\n    return a + b", "is_final": True},
    )
    submission_id = submit_resp.json()["data"]["id"]

    grade_resp = client.patch(
        f"{API}/submissions/{submission_id}/grade",
        headers=teacher_headers,
        json={"score": 7, "feedback": "Жақсы, бірақ айнымалы атауларын жақсартуға болады"},
    )
    assert grade_resp.status_code == 200
    data = grade_resp.json()["data"]
    assert data["score"] == 7
    assert data["graded_by_teacher"] is True
    assert "Жақсы" in data["teacher_feedback"]


def test_grade_submission_forbidden_for_non_owner_teacher(client: TestClient):
    teacher_token, _ = _register(client, "teacher")
    other_teacher_token, _ = _register(client, "teacher")
    student_token, _ = _register(client, "student")
    teacher_headers = {"Authorization": f"Bearer {teacher_token}"}
    other_headers = {"Authorization": f"Bearer {other_teacher_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    course_id, task_id = _setup_course_lesson_task(client, teacher_headers)
    client.post(f"{API}/courses/{course_id}/enroll", headers=student_headers)
    submit_resp = client.post(
        f"{API}/submissions",
        headers=student_headers,
        json={"task_id": task_id, "language": "python", "code": "def solve(a, b):\n    return a + b", "is_final": True},
    )
    submission_id = submit_resp.json()["data"]["id"]

    resp = client.patch(
        f"{API}/submissions/{submission_id}/grade",
        headers=other_headers,
        json={"score": 1},
    )
    assert resp.status_code == 403


def test_grade_submission_requires_teacher_role(client: TestClient):
    student_token, _ = _register(client, "student")
    resp = client.patch(
        f"{API}/submissions/{uuid.uuid4()}/grade",
        headers={"Authorization": f"Bearer {student_token}"},
        json={"score": 1},
    )
    assert resp.status_code == 403
