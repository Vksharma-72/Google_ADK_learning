import pytest
from fastapi.testclient import TestClient

import app as todo_app


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "todos-test.db"))


@pytest.fixture
def client():
    return TestClient(todo_app.app)


def test_homepage_returns_html(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "My Todos" in response.text


def test_create_and_list_todos(client):
    response = client.post(
        "/todos", json={"title": "Buy milk", "description": "Get oat milk"}
    )
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Buy milk",
        "description": "Get oat milk",
        "completed": False,
    }

    listed = client.get("/todos")
    assert listed.status_code == 200
    assert listed.json() == [response.json()]


def test_get_todo_and_missing_id(client):
    created = client.post(
        "/todos", json={"title": "Read", "description": "Read a book"}
    ).json()

    assert client.get(f"/todos/{created['id']}").json() == created
    assert client.get("/todos/999").status_code == 404


def test_update_todo(client):
    created = client.post(
        "/todos", json={"title": "Draft", "description": "Write draft"}
    ).json()

    response = client.patch(
        f"/todos/{created['id']}", json={"completed": True, "title": "Final draft"}
    )
    assert response.status_code == 200
    assert response.json() == {
        "id": created["id"],
        "title": "Final draft",
        "description": "Write draft",
        "completed": True,
    }
    assert client.put("/todos/999", json={"completed": True}).status_code == 404


def test_toggle_todo_both_directions(client):
    created = client.post(
        "/todos", json={"title": "Toggle", "description": "Flip completion"}
    ).json()

    first_toggle = client.patch(f"/todos/{created['id']}/toggle")
    assert first_toggle.status_code == 200
    assert first_toggle.json()["completed"] is True
    assert first_toggle.json()["title"] == created["title"]

    second_toggle = client.patch(f"/todos/{created['id']}/toggle")
    assert second_toggle.status_code == 200
    assert second_toggle.json()["completed"] is False


def test_toggle_missing_todo_returns_404(client):
    response = client.patch("/todos/999/toggle")
    assert response.status_code == 404


def test_delete_todo(client):
    created = client.post(
        "/todos", json={"title": "Temporary", "description": "Remove me"}
    ).json()

    assert client.delete(f"/todos/{created['id']}").status_code == 204
    assert client.get(f"/todos/{created['id']}").status_code == 404
    assert client.delete("/todos/999").status_code == 404
