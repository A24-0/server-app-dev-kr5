import pytest
from fastapi.testclient import TestClient


def test_ws_connect_ok(client: TestClient) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "join"
        assert msg["room_id"] == "python"
        assert msg["username"] == "alice"


def test_ws_send_message(client: TestClient) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Всем привет"})
        msg = ws.receive_json()
        assert msg == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_ws_two_clients_receive_same_message(client: TestClient) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as a, client.websocket_connect(
        "/ws/rooms/python?username=bob"
    ) as b:
        a.receive_json()
        b.receive_json()
        a.receive_json()
        a.send_json({"type": "message", "text": "hi all"})
        ma = a.receive_json()
        mb = b.receive_json()
        assert ma == mb == {"type": "message", "room_id": "python", "username": "alice", "text": "hi all"}


def test_ws_rooms_isolated(client: TestClient) -> None:
    with client.websocket_connect("/ws/rooms/r1?username=alice") as a:
        a.receive_json()
        a.send_json({"type": "message", "text": "only r1"})
        m = a.receive_json()
        assert m["room_id"] == "r1"
    with client.websocket_connect("/ws/rooms/r2?username=bob") as b:
        msg = b.receive_json()
        assert msg["type"] == "join"
        assert msg["room_id"] == "r2"


def test_ws_message_too_long(client: TestClient) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "x" * 301})
        msg = ws.receive_json()
        assert msg == {"type": "error", "detail": "Message is too long"}


def test_ws_disconnect_removes_user_from_http_list(client: TestClient) -> None:
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        r = client.get("/rooms/python/users")
        assert r.json()["users"] == ["alice"]
    r2 = client.get("/rooms/python/users")
    assert r2.json()["users"] == []
