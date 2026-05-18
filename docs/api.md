# SmartTasker AI — REST API Reference

Base URL: `/api/`

All endpoints require authentication (session cookie). Unauthenticated requests return `403`.

---

## Tasks

### List tasks
`GET /api/tasks/`

Query params:
- `status` — `todo`, `in_progress`, `done`
- `priority` — `low`, `medium`, `high`, `critical`
- `category` — category ID
- `search` — searches title and description

Response:
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Write tests",
      "priority": "high",
      "status": "todo",
      "deadline": "2024-12-01T10:00:00Z",
      "is_overdue": false,
      "days_until_deadline": 3
    }
  ]
}
```

### Create task
`POST /api/tasks/`

Body:
```json
{
  "title": "Deploy to production",
  "priority": "critical",
  "status": "todo",
  "deadline": "2024-11-30T18:00:00Z",
  "recurrence": "none"
}
```

### Task detail
`GET /api/tasks/<id>/`

### Update task
`PATCH /api/tasks/<id>/`

### Delete task
`DELETE /api/tasks/<id>/` → `204 No Content`

### Mark complete
`POST /api/tasks/<id>/complete/`

Returns the updated task object.

---

## Categories

### List categories
`GET /api/categories/`

### Create category
`POST /api/categories/`
```json
{"name": "Work", "color": "#0d6efd"}
```

---

## AI Suggestions

### Get suggestions
`GET /api/suggestions/`

Returns up to 5 highest-priority incomplete tasks with scores and reasons.

```json
[
  {
    "task": { "id": 3, "title": "Fix login bug", ... },
    "score": 95,
    "reason": "This task is overdue · Critical priority"
  }
]
```
