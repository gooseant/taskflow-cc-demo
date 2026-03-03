"""FastAPI application — task management API."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from app.models import Task, TaskCreate, TaskUpdate, Status, Priority
from app.store import TaskStore
from app.utils import sort_tasks, filter_tasks, compute_stats, validate_tags

app = FastAPI(title="TaskFlow", version="0.1.0")
store = TaskStore()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(data: TaskCreate):
    if data.tags:
        data.tags = validate_tags(data.tags)
    return store.create(data)


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    status: Status | None = None,
    priority: Priority | None = None,
    tag: str | None = None,
    overdue: bool = False,
    sort_by: str = Query(default="priority", pattern="^(priority|created_at|due_date|status)$"),
):
    tasks = store.list_all()
    tasks = filter_tasks(tasks, status=status, priority=priority, tag=tag, overdue_only=overdue)
    tasks = sort_tasks(tasks, by=sort_by)
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: str):
    task = store.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: str, data: TaskUpdate):
    if data.tags is not None:
        data.tags = validate_tags(data.tags)
    task = store.update(task_id, data)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: str):
    if not store.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")


@app.get("/stats")
def get_stats():
    return compute_stats(store.list_all())
