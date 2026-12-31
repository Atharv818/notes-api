import pytest
from fastapi.testclient import TestClient

from main import app, run_query


@pytest.fixture
def client():
    with TestClient(app) as test_client:          # startup creates the table
        run_query("TRUNCATE notes RESTART IDENTITY")  # empty it for each test
        yield test_client


def test_list_is_empty_at_start(client):
    response = client.get("/notes")
    assert response.status_code == 200
    assert response.json() == {}


def test_note_is_saved_in_database(client):
    response = client.post("/notes", json={"text": "Learn pytest"})
    assert response.status_code == 201
    assert run_query("SELECT text FROM notes") == [("Learn pytest",)]


def test_note_without_text_is_rejected(client):
    response = client.post("/notes", json={})
    assert response.status_code == 422


def test_delete_missing_note(client):
    response = client.delete("/notes/99")
    assert response.status_code == 404

    