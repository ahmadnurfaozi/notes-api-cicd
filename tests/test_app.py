import pytest

from app import app


@pytest.fixture
def client():
    return app.test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_ready_when_database_answers(client):
    assert client.get("/ready").status_code == 200


def test_created_note_is_listed(client):
    created = client.post("/notes", json={"text": "  buy milk  "})
    assert created.status_code == 201

    notes = client.get("/notes").json
    assert {"id": created.json["id"], "text": "buy milk"}.items() <= notes[-1].items()


@pytest.mark.parametrize("body", [{}, {"text": "   "}, {"text": 5}, ["text"]])
def test_invalid_note_is_rejected(client, body):
    assert client.post("/notes", json=body).status_code == 400


def test_not_ready_without_database(client, monkeypatch):
    monkeypatch.setenv("DB_PORT", "1")
    assert client.get("/ready").status_code == 503
    assert client.get("/health").status_code == 200