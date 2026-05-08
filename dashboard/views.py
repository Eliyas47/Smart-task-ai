from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from tasks.models import Task
from .ai_engine import get_suggestions
from tasks.services.analytics import TaskAnalyticsService
from tasks.services.activity import recent_activities


@login_required
def index(request):
    user = request.user
    all_tasks = Task.objects.filter(user=user)
    analytics = TaskAnalyticsService(all_tasks.select_related('category'))
    metrics = analytics.metrics()

    # Stats
    total = metrics.total
    completed = metrics.completed
    in_progress = metrics.in_progress
    overdue = analytics.overdue_tasks()

    # Recent activity feed (last 10 updated tasks)
    recent_tasks = all_tasks.order_by('-updated_at')[:10]

    # AI suggestions
    incomplete_tasks = all_tasks.exclude(status='done')
    suggestions = get_suggestions(incomplete_tasks)

    # Upcoming deadlines (next 7 days)
    now = timezone.now()
    upcoming = all_tasks.filter(
        deadline__gte=now,
        deadline__lte=now + timezone.timedelta(days=7),
    ).exclude(status='done').order_by('deadline')[:5]

    context = {
        'total': total,
        'completed': completed,
        'in_progress': in_progress,
        'overdue_count': len(overdue),
        'recent_tasks': recent_tasks,
        'suggestions': suggestions,
        'upcoming': upcoming,
        'completion_rate': round((completed / total * 100) if total else 0),
        'due_soon_count': len(analytics.due_soon_tasks()),
        'recurring_count': metrics.recurring,
        'recent_activities': recent_activities(user, limit=8),
    }
    return render(request, 'dashboard/index.html', context)
