"""In-memory task store — no database required for the demo."""

from __future__ import annotations

from datetime import datetime, timezone

from app.models import Task, TaskCreate, TaskUpdate, Status


class TaskStore:
    """Thread-unsafe in-memory store. Fine for a demo."""

    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}

    def create(self, data: TaskCreate) -> Task:
        task = Task(
            title=data.title,
            description=data.description,
            priority=data.priority,
            tags=data.tags,
            due_date=data.due_date,
        )
        self._tasks[task.id] = task
        return task

    def get(self, task_id: str) -> Task | None:
        return self._tasks.get(task_id)

    def list_all(self) -> list[Task]:
        return list(self._tasks.values())

    def update(self, task_id: str, data: TaskUpdate) -> Task | None:
        task = self._tasks.get(task_id)
        if task is None:
            return None

        updates = data.model_dump(exclude_unset=True)

        # Track completion timestamp
        if "status" in updates and updates["status"] == Status.DONE and task.status != Status.DONE:
            updates["completed_at"] = datetime.now(timezone.utc)
        elif "status" in updates and updates["status"] != Status.DONE:
            updates["completed_at"] = None

        updated = task.model_copy(update=updates)
        self._tasks[task_id] = updated
        return updated

    def delete(self, task_id: str) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def clear(self) -> int:
        count = len(self._tasks)
        self._tasks.clear()
        return count
