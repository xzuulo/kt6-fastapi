import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_read_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "API заметок"}


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "redis": "ok"}


def test_create_and_get_notes(client):
    create_response = client.post("/notes", json={"text": "Проверка Docker"})
    get_response = client.get("/notes")

    assert create_response.status_code == 201
    assert create_response.json()["text"] == "Проверка Docker"
    assert create_response.json() in get_response.json()
