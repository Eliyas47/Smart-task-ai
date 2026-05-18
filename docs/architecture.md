# SmartTasker AI — Architecture

## Overview

SmartTasker AI is a Django monolith with three core apps and a REST API layer.

```
smarttasker/        ← project config (settings, urls, wsgi)
accounts/           ← custom user model, auth views
tasks/              ← Task and Category models, CRUD views
dashboard/          ← activity feed, stats, AI engine
api/                ← DRF REST endpoints
templates/          ← Django HTML templates (Bootstrap 5)
static/             ← CSS, JS assets
```

## Data Model

```
CustomUser (AbstractUser)
  └── Task (many)
        └── Category (FK, optional)

Task fields:
  title, description, priority (low/medium/high/critical),
  status (todo/in_progress/done), deadline, recurrence,
  created_at, updated_at, completed_at
```

## AI Suggestion Engine

Located in `dashboard/ai_engine.py`. Pure Python, no external ML dependencies.

Scoring formula per task:

| Component | Max points |
|---|---|
| Priority score | 40 |
| Urgency (deadline proximity) | 50 |
| Status bonus | 15 |
| Recurrence bonus | 5 |

Overdue tasks receive the maximum urgency score (50). Tasks with no deadline receive 5.
Results are sorted descending and the top 5 are returned with a human-readable reason string.

## REST API

Base path: `/api/`

| Method | Endpoint | Description |
|---|---|---|
| GET/POST | `/api/tasks/` | List / create tasks |
| GET/PUT/PATCH/DELETE | `/api/tasks/<id>/` | Task detail |
| POST | `/api/tasks/<id>/complete/` | Mark complete |
| GET/POST | `/api/categories/` | List / create categories |
| GET | `/api/suggestions/` | AI-ranked suggestions |

Authentication: session-based (cookie). All endpoints require login.

## Request/Response Flow

```
Browser → Django URL router
  → View (function or class-based)
    → Model query (ORM)
      → Template render / JSON response
```

## Deployment

The app is containerised via Docker. Gunicorn serves the WSGI app. Static files are served by WhiteNoise middleware — no separate static server needed for simple deployments.

```
docker build -t smarttasker .
docker run -p 8000:8000 -e SECRET_KEY=... smarttasker
```
