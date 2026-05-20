from threading import Lock
from typing import Optional

from app.schemas import TaskCreate, TaskResponse


class TaskStorage:
    def __init__(self) -> None:
        self._lock = Lock()
        self._tasks: dict[int, TaskResponse] = {}
        self._next_id = 1

    def reset(self) -> None:
        with self._lock:
            self._tasks.clear()
            self._next_id = 1

    def create(self, data: TaskCreate, owner_id: int) -> TaskResponse:
        with self._lock:
            tid = self._next_id
            self._next_id += 1
            task = TaskResponse(
                id=tid,
                title=data.title,
                description=data.description,
                status=data.status,
                priority=data.priority,
                owner_id=owner_id,
            )
            self._tasks[tid] = task
            return task

    def get(self, task_id: int) -> Optional[TaskResponse]:
        with self._lock:
            return self._tasks.get(task_id)

    def delete(self, task_id: int) -> bool:
        with self._lock:
            if task_id not in self._tasks:
                return False
            del self._tasks[task_id]
            return True

    def update_status(self, task_id: int, status: str) -> Optional[TaskResponse]:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return None
            updated = task.model_copy(update={"status": status})
            self._tasks[task_id] = updated
            return updated

    def list_for_owner(
        self,
        owner_id: int,
        status: Optional[str] = None,
        min_priority: Optional[int] = None,
    ) -> list[TaskResponse]:
        with self._lock:
            items = [t for t in self._tasks.values() if t.owner_id == owner_id]
        if status is not None:
            items = [t for t in items if t.status == status]
        if min_priority is not None:
            items = [t for t in items if t.priority >= min_priority]
        return sorted(items, key=lambda t: t.id)

    def list_all(self) -> list[TaskResponse]:
        with self._lock:
            return sorted(self._tasks.values(), key=lambda t: t.id)

    def stats(self) -> tuple[int, dict[str, int]]:
        with self._lock:
            tasks = list(self._tasks.values())
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for t in tasks:
            by_status[t.status] = by_status.get(t.status, 0) + 1
        return len(tasks), by_status
