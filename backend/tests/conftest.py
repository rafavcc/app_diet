import os
import sys
import tempfile
from pathlib import Path

# Must run before the app is imported, so tests never touch the real database.
_tmp = tempfile.TemporaryDirectory()
os.environ["FOOD_INTAKE_DATABASE_URL"] = f"sqlite:///{Path(_tmp.name) / 'test.db'}"
os.environ["FOOD_INTAKE_LOG_LEVEL"] = "ERROR"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from database import Base, engine
from main import app


@pytest.fixture
def client():
    assert _tmp.name in str(engine.url)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        yield test_client


@pytest.fixture
def food(client):
    body = {"name": "Rice", "carb_per_100g": 28, "prot_per_100g": 2.5, "fats_per_100g": 0.2}
    return client.post("/foods", json=body).json()


@pytest.fixture
def log(client, food):
    def _log(when: str, meal: str = "lunch", grams: float = 100) -> dict:
        body = {"food_id": food["id"], "grams": grams, "meal_type": meal, "datetime": when}
        response = client.post("/entries", json=body)
        assert response.status_code == 201
        return response.json()

    return _log
