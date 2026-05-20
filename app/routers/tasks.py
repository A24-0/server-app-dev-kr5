from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, TaskResponse, TaskStatusPatch, UserPublic
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(
    body: TaskCreate,
    user: Annotated[UserPublic, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> TaskResponse:
    return storage.create(body, user.id)


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    user: Annotated[UserPublic, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
) -> list[TaskResponse]:
    return storage.list_for_owner(user.id, status=status, min_priority=min_priority)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    user: Annotated[UserPublic, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> TaskResponse:
    task = storage.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=404)
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def patch_task_status(
    task_id: int,
    body: TaskStatusPatch,
    user: Annotated[UserPublic, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> TaskResponse:
    task = storage.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=404)
    updated = storage.update_status(task_id, body.status)
    if updated is None:
        raise HTTPException(status_code=404)
    return updated


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    user: Annotated[UserPublic, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    task = storage.get(task_id)
    if task is None or task.owner_id != user.id:
        raise HTTPException(status_code=404)
    storage.delete(task_id)
    return Response(status_code=204)
