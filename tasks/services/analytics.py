from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from datetime import timedelta
from typing import Iterable, Optional

from django.utils import timezone

from tasks.models import Task


@dataclass(frozen=True)
class TaskMetrics:
    total: int
    completed: int
    in_progress: int
    todo: int
    overdue: int
    completion_rate: float
    due_soon: int
    recurring: int
    average_days_to_deadline: Optional[float]

    def as_dict(self) -> dict:
        return asdict(self)


class TaskAnalyticsService:
    """Aggregate task data into production-friendly metrics and breakdowns."""

    def __init__(self, tasks: Iterable[Task]):
        self.tasks = list(tasks)

    def metrics(self) -> TaskMetrics:
        total = len(self.tasks)
        completed = sum(1 for task in self.tasks if task.status == Task.STATUS_DONE)
        in_progress = sum(1 for task in self.tasks if task.status == Task.STATUS_IN_PROGRESS)
        todo = sum(1 for task in self.tasks if task.status == Task.STATUS_TODO)
        overdue = sum(1 for task in self.tasks if task.is_overdue)
        due_soon = sum(1 for task in self.tasks if self._is_due_soon(task))
        recurring = sum(1 for task in self.tasks if task.recurrence != Task.RECURRENCE_NONE)

        future_deadlines = [task.days_until_deadline for task in self.tasks if task.days_until_deadline is not None]
        avg_days = round(sum(future_deadlines) / len(future_deadlines), 1) if future_deadlines else None
        completion_rate = round((completed / total * 100.0) if total else 0.0, 1)

        return TaskMetrics(
            total=total,
            completed=completed,
            in_progress=in_progress,
            todo=todo,
            overdue=overdue,
            completion_rate=completion_rate,
            due_soon=due_soon,
            recurring=recurring,
            average_days_to_deadline=avg_days,
        )

    def priority_breakdown(self) -> dict[str, int]:
        return self._counter(Task.PRIORITY_CHOICES, attr="priority")

    def status_breakdown(self) -> dict[str, int]:
        return self._counter(Task.STATUS_CHOICES, attr="status")

    def recurrence_breakdown(self) -> dict[str, int]:
        return self._counter(Task.RECURRENCE_CHOICES, attr="recurrence")

    def category_breakdown(self) -> list[dict[str, object]]:
        counts = Counter(task.category.name if task.category else "Uncategorized" for task in self.tasks)
        return [{"name": name, "count": count} for name, count in counts.most_common()]

    def due_soon_tasks(self, days: int = 7) -> list[Task]:
        horizon = timezone.now() + timedelta(days=days)
        now = timezone.now()
        return [
            task
            for task in self.tasks
            if task.deadline and task.status != Task.STATUS_DONE and now <= task.deadline <= horizon
        ]

    def overdue_tasks(self) -> list[Task]:
        return [task for task in self.tasks if task.is_overdue]

    def _is_due_soon(self, task: Task, days: int = 7) -> bool:
        if not task.deadline or task.status == Task.STATUS_DONE:
            return False
        now = timezone.now()
        return now <= task.deadline <= now + timedelta(days=days)

    def _counter(self, choices, attr: str) -> dict[str, int]:
        keys = [choice[0] for choice in choices]
        counts = Counter(getattr(task, attr) for task in self.tasks)
        return {key: counts.get(key, 0) for key in keys}
