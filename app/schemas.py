from typing import Literal, Optional

from pydantic import BaseModel, Field


class UserPublic(BaseModel):
    id: int
    role: str


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: Optional[str] = None
    status: Literal["todo", "in_progress", "done"]
    priority: int = Field(ge=1, le=5)


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: Literal["todo", "in_progress", "done"]
    priority: int
    owner_id: int


class TaskStatusPatch(BaseModel):
    status: Literal["todo", "in_progress", "done"]


class AdminStatsResponse(BaseModel):
    total_tasks: int
    by_status: dict[str, int]


class RoomUsersResponse(BaseModel):
    room_id: str
    users: list[str]
