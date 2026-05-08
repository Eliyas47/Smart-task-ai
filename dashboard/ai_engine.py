"""
AI Suggestion Engine for SmartTasker.

Uses a rule-based scoring system to prioritize tasks based on:
- Urgency: how close the deadline is
- Importance: task priority level
- Status: current progress
- Recurrence: recurring tasks get a slight boost
"""
from django.utils import timezone
from datetime import timedelta


PRIORITY_SCORES = {
    'critical': 40,
    'high': 30,
    'medium': 20,
    'low': 10,
}

STATUS_SCORES = {
    'todo': 15,
    'in_progress': 10,
    'done': 0,
}


def _urgency_score(task):
    """Score based on deadline proximity."""
    if not task.deadline:
        return 5  # no deadline = low urgency

    now = timezone.now()
    delta = task.deadline - now

    if delta.total_seconds() < 0:
        return 50  # overdue — highest urgency
    elif delta <= timedelta(hours=24):
        return 45
    elif delta <= timedelta(days=3):
        return 35
    elif delta <= timedelta(days=7):
        return 25
    elif delta <= timedelta(days=14):
        return 15
    else:
        return 5


def _recurrence_bonus(task):
    return 5 if task.recurrence != 'none' else 0


def score_task(task):
    """Compute a composite AI priority score for a task."""
    if task.status == 'done':
        return 0

    score = (
        PRIORITY_SCORES.get(task.priority, 10)
        + STATUS_SCORES.get(task.status, 0)
        + _urgency_score(task)
        + _recurrence_bonus(task)
    )
    return score


def get_suggestions(tasks, top_n=5):
    """
    Return a list of (task, score, reason) tuples sorted by AI score descending.
    Only includes incomplete tasks.
    """
    scored = []
    for task in tasks:
        if task.status == 'done':
            continue
        score = score_task(task)
        reason = _build_reason(task, score)
        scored.append((task, score, reason))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_n]


def _build_reason(task, score):
    """Generate a human-readable explanation for the suggestion."""
    reasons = []

    if task.is_overdue:
        reasons.append('This task is overdue')
    elif task.deadline:
        days = task.days_until_deadline
        if days is not None and days <= 1:
            reasons.append('Deadline is within 24 hours')
        elif days is not None and days <= 3:
            reasons.append(f'Deadline in {days} days')

    if task.priority in ('critical', 'high'):
        reasons.append(f'{task.get_priority_display()} priority')

    if task.status == 'in_progress':
        reasons.append('Already in progress')

    if task.recurrence != 'none':
        reasons.append(f'Recurring {task.recurrence}')

    if not reasons:
        reasons.append('Scheduled task')

    return ' · '.join(reasons)
