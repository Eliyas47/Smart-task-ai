from __future__ import annotations

from django.db.models import QuerySet

from tasks.models import Task, TaskActivity


def log_activity(user, action: str, task: Task | None = None, task_title: str | None = None, summary: str = '') -> TaskActivity:
    """Persist a durable audit event for task operations."""
    return TaskActivity.objects.create(
        user=user,
        task=task,
        task_title=task_title or (task.title if task else ''),
        action=action,
        summary=summary or action.replace('_', ' ').title(),
    )


def recent_activities(user, limit: int = 20) -> QuerySet[TaskActivity]:
    return TaskActivity.objects.filter(user=user).select_related('task').order_by('-created_at')[:limit]
