"""Utility functions for task processing — intentionally under-tested."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from collections import Counter

from app.models import Task, Priority, Status


def slugify(text: str) -> str:
    """Convert a string to a URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")


def is_overdue(task: Task) -> bool:
    """Check whether a task is past its due date and not completed."""
    if task.status == Status.DONE:
        return False
    if task.due_date is None:
        return False
    now = datetime.now(timezone.utc)
    if task.due_date.tzinfo is None:
        return task.due_date < now.replace(tzinfo=None)
    return task.due_date < now


def priority_score(priority: Priority) -> int:
    """Return a numeric score for sorting (higher = more urgent)."""
    return {
        Priority.LOW: 1,
        Priority.MEDIUM: 2,
        Priority.HIGH: 3,
        Priority.CRITICAL: 4,
    }[priority]


def sort_tasks(tasks: list[Task], by: str = "priority") -> list[Task]:
    """Sort tasks by the given field.

    Supported fields: priority, created_at, due_date, status.
    """
    if by == "priority":
        return sorted(tasks, key=lambda t: priority_score(t.priority), reverse=True)
    elif by == "created_at":
        return sorted(tasks, key=lambda t: t.created_at)
    elif by == "due_date":
        return sorted(
            tasks,
            key=lambda t: (t.due_date is None, t.due_date or datetime.max),
        )
    elif by == "status":
        order = [Status.IN_PROGRESS, Status.TODO, Status.BLOCKED, Status.DONE]
        return sorted(tasks, key=lambda t: order.index(t.status))
    else:
        raise ValueError(f"Unknown sort field: {by}")


def filter_tasks(
    tasks: list[Task],
    *,
    status: Status | None = None,
    priority: Priority | None = None,
    tag: str | None = None,
    overdue_only: bool = False,
) -> list[Task]:
    """Filter tasks by one or more criteria."""
    result = list(tasks)
    if status is not None:
        result = [t for t in result if t.status == status]
    if priority is not None:
        result = [t for t in result if t.priority == priority]
    if tag is not None:
        result = [t for t in result if tag in t.tags]
    if overdue_only:
        result = [t for t in result if is_overdue(t)]
    return result


def compute_stats(tasks: list[Task]) -> dict:
    """Return summary statistics for a list of tasks."""
    total = len(tasks)
    if total == 0:
        return {
            "total": 0,
            "by_status": {},
            "by_priority": {},
            "overdue_count": 0,
            "completion_rate": 0.0,
            "tag_counts": {},
        }

    by_status = Counter(t.status.value for t in tasks)
    by_priority = Counter(t.priority.value for t in tasks)
    overdue_count = sum(1 for t in tasks if is_overdue(t))
    done_count = by_status.get("done", 0)
    completion_rate = round(done_count / total * 100, 1)

    tag_counts: Counter[str] = Counter()
    for t in tasks:
        tag_counts.update(t.tags)

    return {
        "total": total,
        "by_status": dict(by_status),
        "by_priority": dict(by_priority),
        "overdue_count": overdue_count,
        "completion_rate": completion_rate,
        "tag_counts": dict(tag_counts),
    }


def format_duration(seconds: int) -> str:
    """Format a duration in seconds to a human-readable string."""
    if seconds < 0:
        return "0s"
    if seconds < 60:
        return f"{seconds}s"
    if seconds < 3600:
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}m {secs}s" if secs else f"{minutes}m"
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    if minutes:
        return f"{hours}h {minutes}m"
    return f"{hours}h"


def validate_tags(tags: list[str]) -> list[str]:
    """Normalize and validate a list of tags.

    Rules: lowercase, strip whitespace, remove duplicates, reject empty strings,
    max 10 tags, each tag max 30 chars.
    """
    seen: set[str] = set()
    result: list[str] = []
    for tag in tags:
        normalized = tag.lower().strip()
        if not normalized:
            continue
        if len(normalized) > 30:
            raise ValueError(f"Tag too long (max 30 chars): '{normalized}'")
        if normalized not in seen:
            seen.add(normalized)
            result.append(normalized)
    if len(result) > 10:
        raise ValueError(f"Too many tags (max 10, got {len(result)})")
    return result
