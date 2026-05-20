from collections import defaultdict
from threading import Lock
from typing import Any

from fastapi import WebSocket


class RoomManager:
    def __init__(self) -> None:
        self._lock = Lock()
        self._rooms: dict[str, dict[str, set[WebSocket]]] = defaultdict(lambda: defaultdict(set))

    def reset(self) -> None:
        with self._lock:
            self._rooms.clear()

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        with self._lock:
            self._rooms[room_id][username].add(websocket)

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        with self._lock:
            if room_id not in self._rooms:
                return
            users = self._rooms[room_id]
            if username not in users:
                return
            users[username].discard(websocket)
            if not users[username]:
                del users[username]
            if not users:
                del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict[str, Any]) -> None:
        sockets: list[WebSocket] = []
        with self._lock:
            if room_id not in self._rooms:
                return
            for conns in self._rooms[room_id].values():
                for ws in conns:
                    sockets.append(ws)
        for ws in sockets:
            try:
                await ws.send_json(payload)
            except Exception:
                pass

    def get_users(self, room_id: str) -> list[str]:
        with self._lock:
            if room_id not in self._rooms:
                return []
            return sorted(self._rooms[room_id].keys())
