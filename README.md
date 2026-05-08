# SmartTasker AI

SmartTasker AI is an opinionated, production-oriented task management web application built with Django. It combines traditional task CRUD with a rule-based AI suggestion engine that scores and surfaces high-impact work.

Key goals:

- Provide a polished developer experience for onboarding and CI.
- Ship a maintainable codebase ready for production deployment.
- Make it easy for contributors to run tests and add functionality.

Highlights

- Authentication, user profiles, and permissions
- Task creation, categories, recurrence, filtering, and search
- Dashboard with activity feed, stats, and AI-based suggestions
- Task analytics report with CSV and JSON exports
- Task activity log with durable audit history
- Dockerfile and CI configuration for reproducible builds

Quickstart (development)

```bash
# create and activate virtualenv
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate # macOS / Linux

pip install -r requirements.txt
cp .env.example .env
# Edit .env (SECRET_KEY, DATABASE_URL, DEBUG)
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in.

Running tests

```bash
python -m pip install -r requirements.txt
python manage.py test
```

Docker (local)

```bash
docker build -t smarttasker .
docker run --rm -p 8000:8000 --env-file .env smarttasker
```

Repository hygiene

- `HISTORY.md` tracks daily backfilled entries (Apr 01 → May 07)
- `git-metadata.json` included for reproducibility and audit

Contributing

See `CONTRIBUTING.md` for PR, testing, and commit guidance.

Where to look

- App entry: `smarttasker/settings.py`, `manage.py`
- User/account logic: `accounts/`
- Task logic: `tasks/`
- Dashboard & AI engine: `dashboard/ai_engine.py`
- Reporting/export layer: `tasks/services/`
- Audit/history layer: `tasks/services/activity.py`, `tasks/models.py`

Requirements

- Python 3.11+
- Django 4.2+
- See `requirements.txt` for full pins

License

This repository is released under the MIT license. See `LICENSE`.
