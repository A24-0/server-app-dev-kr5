import pytest
from fastapi.testclient import TestClient


def test_users_me(client: TestClient) -> None:
    r = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r.status_code == 200
    assert r.json() == {"id": 10, "role": "user"}


def test_users_me_no_header_401(client: TestClient) -> None:
    r = client.get("/users/me")
    assert r.status_code == 401


def test_admin_stats_forbidden_for_user(client: TestClient) -> None:
    r = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r.status_code == 403


def test_admin_stats_ok_for_admin(client: TestClient) -> None:
    client.post(
        "/tasks",
        headers={"X-User-Id": "1", "X-User-Role": "user"},
        json={"title": "one", "status": "todo", "priority": 1},
    )
    client.post(
        "/tasks",
        headers={"X-User-Id": "1", "X-User-Role": "user"},
        json={"title": "two", "status": "in_progress", "priority": 2},
    )
    client.post(
        "/tasks",
        headers={"X-User-Id": "2", "X-User-Role": "user"},
        json={"title": "thr", "status": "done", "priority": 3},
    )
    r = client.get("/admin/stats", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert r.status_code == 200
    data = r.json()
    assert data["total_tasks"] == 3
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["in_progress"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task_via_tasks(client: TestClient) -> None:
    cr = client.post(
        "/tasks",
        headers={"X-User-Id": "10", "X-User-Role": "user"},
        json={"title": "foreign", "status": "todo", "priority": 1},
    )
    tid = cr.json()["id"]
    r = client.delete(f"/tasks/{tid}", headers={"X-User-Id": "20", "X-User-Role": "user"})
    assert r.status_code == 404


def test_admin_can_delete_foreign_task(client: TestClient) -> None:
    cr = client.post(
        "/tasks",
        headers={"X-User-Id": "10", "X-User-Role": "user"},
        json={"title": "foreign", "status": "todo", "priority": 1},
    )
    tid = cr.json()["id"]
    r = client.delete(f"/admin/tasks/{tid}", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert r.status_code == 204
    r2 = client.get(f"/tasks/{tid}", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert r2.status_code == 404


def test_openapi_tags_grouping(client: TestClient) -> None:
    schema = client.app.openapi()
    paths = schema["paths"]
    for key, methods in paths.items():
        if key.startswith("/tasks"):
            for op in methods.values():
                if isinstance(op, dict) and "tags" in op:
                    assert op["tags"] == ["tasks"]
        if key.startswith("/users"):
            for op in methods.values():
                if isinstance(op, dict) and "tags" in op:
                    assert op["tags"] == ["users"]
        if key.startswith("/admin"):
            for op in methods.values():
                if isinstance(op, dict) and "tags" in op:
                    assert op["tags"] == ["admin"]
