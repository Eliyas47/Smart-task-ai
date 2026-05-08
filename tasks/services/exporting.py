from __future__ import annotations

import csv
import io
import json
from datetime import datetime

from django.http import HttpResponse

from tasks.models import Task


CSV_HEADERS = [
    "id",
    "title",
    "description",
    "priority",
    "status",
    "category",
    "deadline",
    "recurrence",
    "created_at",
    "updated_at",
    "completed_at",
    "is_overdue",
]


class TaskExportService:
    """Produce portable exports for a user's task list."""

    def __init__(self, tasks):
        self.tasks = list(tasks)

    def to_csv(self) -> str:
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for task in self.tasks:
            writer.writerow(self._serialize_task(task))
        return buffer.getvalue()

    def to_json(self) -> str:
        return json.dumps([self._serialize_task(task) for task in self.tasks], indent=2, default=str)

    def response_csv(self, filename: str = "tasks.csv") -> HttpResponse:
        response = HttpResponse(self.to_csv(), content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    def response_json(self, filename: str = "tasks.json") -> HttpResponse:
        response = HttpResponse(self.to_json(), content_type="application/json")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    def _serialize_task(self, task: Task) -> dict:
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "status": task.status,
            "category": task.category.name if task.category else "",
            "deadline": self._format_dt(task.deadline),
            "recurrence": task.recurrence,
            "created_at": self._format_dt(task.created_at),
            "updated_at": self._format_dt(task.updated_at),
            "completed_at": self._format_dt(task.completed_at),
            "is_overdue": task.is_overdue,
        }

    def _format_dt(self, value):
        if value is None:
            return ""
        if isinstance(value, datetime):
            return value.isoformat()
        return str(value)
