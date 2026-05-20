from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.dependencies import get_current_user, get_storage, require_admin
from app.schemas import AdminStatsResponse, TaskCreate, TaskResponse, TaskStatusPatch, UserPublic
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStatsResponse)
def admin_stats(
    _: Annotated[UserPublic, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> AdminStatsResponse:
    total, by_status = storage.stats()
    return AdminStatsResponse(total_tasks=total, by_status=by_status)


@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    _: Annotated[UserPublic, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Response:
    if not storage.delete(task_id):
        raise HTTPException(status_code=404)
    return Response(status_code=204)
