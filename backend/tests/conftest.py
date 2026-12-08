"""
Pytest конфигурациясы.

Тесттер нақты PostgreSQL дерекқорына қарсы жұмыс істейді (.env ішіндегі
DATABASE_URL бойынша). Әр тест бірегей (уникалды) email қолданады, сондықтан
тесттер бір-біріне кедергі жасамайды және арнайы тазалау талап етілмейді.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client() -> TestClient:
    return TestClient(app)
