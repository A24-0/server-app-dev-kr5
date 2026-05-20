import os
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from app.room_manager import RoomManager
from app.routers import admin, tasks, users
from app.schemas import RoomUsersResponse

room_manager = RoomManager()

app = FastAPI()

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}


@app.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
def room_users(room_id: str) -> RoomUsersResponse:
    return RoomUsersResponse(room_id=room_id, users=room_manager.get_users(room_id))


@app.websocket("/ws/rooms/{room_id}")
async def ws_room(room_id: str, websocket: WebSocket) -> None:
    username = websocket.query_params.get("username")
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return
    username = username.strip()
    await room_manager.connect(room_id, username, websocket)
    await room_manager.broadcast(
        room_id,
        {"type": "join", "room_id": room_id, "username": username},
    )
    try:
        while True:
            data: Any = await websocket.receive_json()
            if isinstance(data, dict) and data.get("type") == "message":
                text = data.get("text", "")
                if not isinstance(text, str):
                    text = str(text)
                if len(text) > 300:
                    await websocket.send_json({"type": "error", "detail": "Message is too long"})
                    continue
                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    },
                )
    except WebSocketDisconnect:
        pass
    finally:
        room_manager.disconnect(room_id, username, websocket)
        await room_manager.broadcast(
            room_id,
            {"type": "leave", "room_id": room_id, "username": username},
        )
