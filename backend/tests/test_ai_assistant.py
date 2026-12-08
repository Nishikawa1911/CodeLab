"""
AI Programming Assistant модулінің тесттері.

Бұл тесттер нақты сыртқы LLM API-ға сұраныс жібермейді — `.env` ішінде
`AI_PROVIDER=mock` тұрғанда (әдепкі конфигурация) модуль детерминделген
mock-жауап қайтарады, сондықтан тесттер интернетсіз-ақ, тез және тұрақты
жұмыс істейді. Rate limiting үшін `AI_RATE_LIMIT_PER_HOUR` уақытша кішірейтіледі.
"""
import uuid

from fastapi.testclient import TestClient

from app.core.config import settings

API = "/api/v1"


def _register_student(client: TestClient) -> str:
    email = f"ai_student_{uuid.uuid4().hex[:10]}@edu.kz"
    resp = client.post(
        f"{API}/auth/register",
        json={
            "first_name": "AI",
            "last_name": "Student",
            "email": email,
            "password": "password123",
            "role": "student",
        },
    )
    assert resp.status_code == 201
    return resp.json()["data"]["tokens"]["access_token"]


def _headers(client: TestClient) -> dict:
    token = _register_student(client)
    return {"Authorization": f"Bearer {token}"}


def test_explain_code_requires_code(client: TestClient):
    headers = _headers(client)
    resp = client.post(f"{API}/ai/explain", headers=headers, json={"language": "python"})
    assert resp.status_code == 422
    assert resp.json()["success"] is False


def test_explain_code_returns_answer(client: TestClient):
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/explain",
        headers=headers,
        json={"code": "print('hello')", "language": "python"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["mode"] == "explain_code"
    assert len(body["data"]["answer"]) > 0
    assert body["data"]["is_mock"] is True  # AI_PROVIDER=mock әдепкі конфигурацияда


def test_debug_assistant_with_error(client: TestClient):
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/debug",
        headers=headers,
        json={
            "code": "print(x)",
            "language": "python",
            "error_message": "NameError: name 'x' is not defined",
        },
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["mode"] == "debug"
    assert "NameError" in data["answer"] or "қате" in data["answer"].lower()


def test_hint_never_contains_full_code_block(client: TestClient):
    """'Hint-first' талабы: кеңес режимінде дайын толық шешім коды берілмеуі керек."""
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/hint",
        headers=headers,
        json={"code": "def solve(a, b):\n    pass", "language": "python", "hint_level": 3},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["mode"] == "hint"
    assert data["is_partial_hint"] is True
    # Mock-жауапта markdown код блогы («```») болмауы керек — бұл "дайын шешім бермеу" ережесі
    assert "```" not in data["answer"]


def test_code_review(client: TestClient):
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/review",
        headers=headers,
        json={"code": "x=1\ny=2\nprint(x+y)", "language": "python"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["mode"] == "code_review"


def test_algorithm_explanation(client: TestClient):
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/algorithm",
        headers=headers,
        json={"algorithm_name": "bubble sort", "language": "python"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["mode"] == "algorithm_explanation"


def test_complexity_analysis(client: TestClient):
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/complexity",
        headers=headers,
        json={"code": "for i in range(n):\n    for j in range(n):\n        print(i, j)", "language": "python"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["mode"] == "complexity_analysis"
    assert "O(" in data["answer"]


def test_chat_free_question(client: TestClient):
    headers = _headers(client)
    resp = client.post(
        f"{API}/ai/chat",
        headers=headers,
        json={"message": "Python-да список деген не?"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["mode"] == "chat"


def test_ai_requires_authentication(client: TestClient):
    resp = client.post(f"{API}/ai/chat", json={"message": "сәлем"})
    assert resp.status_code == 401


def test_ai_usage_endpoint(client: TestClient):
    headers = _headers(client)
    client.post(f"{API}/ai/chat", headers=headers, json={"message": "1-сұрақ"})
    resp = client.get(f"{API}/ai/usage", headers=headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["used_this_hour"] >= 1
    assert data["remaining_this_hour"] == data["limit_per_hour"] - data["used_this_hour"]


def test_rate_limit_enforced(client: TestClient):
    """AI_RATE_LIMIT_PER_HOUR-ды уақытша 2-ге түсіріп, 3-ші сұраныстың 429 қайтаратынын тексереміз."""
    original_limit = settings.AI_RATE_LIMIT_PER_HOUR
    settings.AI_RATE_LIMIT_PER_HOUR = 2
    try:
        headers = _headers(client)
        r1 = client.post(f"{API}/ai/chat", headers=headers, json={"message": "1"})
        r2 = client.post(f"{API}/ai/chat", headers=headers, json={"message": "2"})
        r3 = client.post(f"{API}/ai/chat", headers=headers, json={"message": "3"})
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r3.status_code == 429
        assert r3.json()["success"] is False
        assert r3.json()["error"]["code"] == "AI_RATE_LIMIT_EXCEEDED"
    finally:
        settings.AI_RATE_LIMIT_PER_HOUR = original_limit


def test_task_context_is_included(client: TestClient):
    """task_id берілсе, тапсырма шарты промпт контекстіне қосылатынын (debug) тексереміз —
    бұл жерде тікелей жауап мәтінін емес, сұраныстың сәтті өтетінін тексереміз, себебі
    mock режимде тапсырма шарты тек промпт ішінде, нақты LLM-ге жіберілгенде ғана көрінеді."""
    teacher_token = _register_teacher(client)
    student_headers = _headers(client)

    course_resp = client.post(
        f"{API}/courses",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={"title": "AI курсы", "description": "д", "language": "python", "category": "Backend"},
    )
    course_id = course_resp.json()["data"]["id"]
    lesson_resp = client.post(
        f"{API}/lessons",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={"course_id": course_id, "title": "сабақ", "order": 1},
    )
    lesson_id = lesson_resp.json()["data"]["id"]
    task_resp = client.post(
        f"{API}/tasks",
        headers={"Authorization": f"Bearer {teacher_token}"},
        json={
            "lesson_id": lesson_id,
            "title": "Қосынды",
            "description": "solve(a, b) жаз",
            "starter_code": {"python": "def solve(a, b):\n    pass"},
            "tests": [{"input": "solve(1, 2)", "expected_output": "3", "is_hidden": False}],
        },
    )
    task_id = task_resp.json()["data"]["id"]

    resp = client.post(
        f"{API}/ai/hint",
        headers=student_headers,
        json={"code": "def solve(a, b):\n    pass", "language": "python", "task_id": task_id},
    )
    assert resp.status_code == 200


def _register_teacher(client: TestClient) -> str:
    email = f"ai_teacher_{uuid.uuid4().hex[:10]}@edu.kz"
    resp = client.post(
        f"{API}/auth/register",
        json={
            "first_name": "AI",
            "last_name": "Teacher",
            "email": email,
            "password": "password123",
            "role": "teacher",
        },
    )
    assert resp.status_code == 201
    return resp.json()["data"]["tokens"]["access_token"]
