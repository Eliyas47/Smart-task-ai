# SmartTasker AI

An intelligent task management system built with Django. Helps users prioritize tasks using a rule-based AI suggestion engine that scores tasks by urgency, importance, and deadline proximity.

## Features

- User authentication — registration, login, profile management
- Task management — create, edit, delete, complete tasks with deadlines
- Task filtering — by status, priority, category, and keyword search
- Categories with custom colors
- Recurring tasks (daily, weekly, monthly)
- Dashboard with activity feed, stats, and upcoming deadlines
- AI suggestion engine — scores and ranks tasks by urgency + importance

## Project Structure

```
accounts/     — custom user model, registration, login, profile
tasks/        — task & category models, views, filtering
dashboard/    — activity feed, stats, AI suggestion engine
templates/    — HTML templates (Bootstrap 5)
static/       — CSS and JS assets
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your SECRET_KEY

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

Visit http://127.0.0.1:8000 — you'll be redirected to the dashboard (login required).

## Running Tests

```bash
python manage.py test accounts tasks dashboard
```

41 tests covering models, views, authentication, filtering, and the AI engine.

## Docker

```bash
docker build -t smarttasker .
docker run -p 8000:8000 smarttasker
```

## AI Suggestion Engine

Located in `dashboard/ai_engine.py`. Scores each incomplete task using:

| Factor | Max Score |
|---|---|
| Priority (critical/high/medium/low) | 40 |
| Urgency (deadline proximity / overdue) | 50 |
| Status (todo vs in-progress) | 15 |
| Recurrence bonus | 5 |

Tasks are ranked by composite score and the top 5 are surfaced on the dashboard with a human-readable explanation.

## Requirements

- Python 3.11
- Django 4.2.13
- See `requirements.txt` for full pinned dependency list
