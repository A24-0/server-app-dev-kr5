import pytest
from fastapi.testclient import TestClient


def test_create_task_success(client: TestClient) -> None:
    r = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={
            "title": "Подготовить тесты",
            "description": "Написать интеграционные тесты для основных сценариев",
            "status": "todo",
            "priority": 4,
        },
    )
    assert r.status_code == 201
    data = r.json()
    assert data["id"] == 1
    assert data["title"] == "Подготовить тесты"
    assert data["description"] == "Написать интеграционные тесты для основных сценариев"
    assert data["status"] == "todo"
    assert data["priority"] == 4
    assert data["owner_id"] == 10


def test_create_task_title_too_short_422(client: TestClient) -> None:
    r = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "ab", "status": "todo", "priority": 1},
    )
    assert r.status_code == 422


def test_missing_user_header_401(client: TestClient) -> None:
    r = client.post(
        "/tasks",
        json={"title": "valid title", "status": "todo", "priority": 1},
    )
    assert r.status_code == 401


def test_user_sees_only_own_tasks(client: TestClient) -> None:
    client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "aaa task", "status": "todo", "priority": 1},
    )
    client.post(
        "/tasks",
        headers={"X-User-Id": "20"},
        json={"title": "bbb task", "status": "done", "priority": 2},
    )
    r = client.get("/tasks", headers={"X-User-Id": "10"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1
    assert items[0]["owner_id"] == 10


def test_filter_tasks_by_status_and_min_priority(client: TestClient) -> None:
    client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "one task", "status": "todo", "priority": 2},
    )
    client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "two task", "status": "todo", "priority": 4},
    )
    client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "three task", "status": "done", "priority": 5},
    )
    r = client.get("/tasks", headers={"X-User-Id": "10"}, params={"status": "todo", "min_priority": 3})
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1
    assert items[0]["title"] == "two task"


def test_patch_status_success(client: TestClient) -> None:
    cr = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "task title", "status": "todo", "priority": 1},
    )
    tid = cr.json()["id"]
    r = client.patch(f"/tasks/{tid}/status", headers={"X-User-Id": "10"}, json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_task_not_found_or_foreign_404(client: TestClient) -> None:
    cr = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "owned", "status": "todo", "priority": 1},
    )
    tid = cr.json()["id"]
    r = client.get(f"/tasks/{tid}", headers={"X-User-Id": "99"})
    assert r.status_code == 404
    r2 = client.get("/tasks/9999", headers={"X-User-Id": "10"})
    assert r2.status_code == 404


def test_delete_task_success(client: TestClient) -> None:
    cr = client.post(
        "/tasks",
        headers={"X-User-Id": "10"},
        json={"title": "del me", "status": "todo", "priority": 1},
    )
    tid = cr.json()["id"]
    r = client.delete(f"/tasks/{tid}", headers={"X-User-Id": "10"})
    assert r.status_code == 204
    r2 = client.get(f"/tasks/{tid}", headers={"X-User-Id": "10"})
    assert r2.status_code == 404


def test_health(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "docker")
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "env": "docker"}
