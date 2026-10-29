import pytest

from app.main import add, create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_add():
    assert add(2, 3) == 5


def test_add_negative():
    assert add(-1, 1) == 0


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_tasks_initially_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client):
    response = client.post("/tasks", json={"title": "Ödevi bitir"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Ödevi bitir", "done": False}

    tasks = client.get("/tasks").get_json()
    assert len(tasks) == 1


def test_create_task_without_title(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 400


def test_add_endpoint(client):
    response = client.get("/add?a=2&b=3")
    assert response.status_code == 200
    assert response.get_json() == {"result": 5}


def test_add_endpoint_invalid(client):
    response = client.get("/add?a=x&b=3")
    assert response.status_code == 400
