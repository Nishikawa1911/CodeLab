"""Аутентификация модулінің тесттері."""
import uuid

from fastapi.testclient import TestClient

API = "/api/v1"


def _unique_email() -> str:
    return f"test_{uuid.uuid4().hex[:10]}@edu.kz"


def test_register_and_login(client: TestClient):
    email = _unique_email()

    register_resp = client.post(
        f"{API}/auth/register",
        json={
            "first_name": "Test",
            "last_name": "User",
            "email": email,
            "password": "password123",
            "role": "student",
        },
    )
    assert register_resp.status_code == 201
    body = register_resp.json()
    assert body["success"] is True
    assert body["data"]["user"]["email"] == email
    assert "access_token" in body["data"]["tokens"]

    login_resp = client.post(f"{API}/auth/login", json={"email": email, "password": "password123"})
    assert login_resp.status_code == 200
    assert login_resp.json()["data"]["user"]["email"] == email


def test_login_with_wrong_password_fails(client: TestClient):
    email = _unique_email()
    client.post(
        f"{API}/auth/register",
        json={"first_name": "A", "last_name": "B", "email": email, "password": "password123"},
    )
    resp = client.post(f"{API}/auth/login", json={"email": email, "password": "wrong-password"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_duplicate_register_returns_409(client: TestClient):
    email = _unique_email()
    payload = {"first_name": "A", "last_name": "B", "email": email, "password": "password123"}
    first = client.post(f"{API}/auth/register", json=payload)
    second = client.post(f"{API}/auth/register", json=payload)
    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "ALREADY_EXISTS"


def test_me_requires_authentication(client: TestClient):
    resp = client.get(f"{API}/auth/me")
    assert resp.status_code == 401


def test_me_returns_current_user(client: TestClient):
    email = _unique_email()
    register_resp = client.post(
        f"{API}/auth/register",
        json={"first_name": "A", "last_name": "B", "email": email, "password": "password123"},
    )
    token = register_resp.json()["data"]["tokens"]["access_token"]

    resp = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["email"] == email


def test_register_as_admin_is_rejected(client):
    import uuid

    resp = client.post(
        "/api/v1/auth/register",
        json={
            "first_name": "Хакер",
            "last_name": "Тест",
            "email": f"admin_{uuid.uuid4().hex[:8]}@test.kz",
            "password": "secret123",
            "role": "admin",
        },
    )
    assert resp.status_code == 422
