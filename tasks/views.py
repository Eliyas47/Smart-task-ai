from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import models
from .models import Task, Category
from .forms import TaskForm, CategoryForm, TaskFilterForm
from .services.analytics import TaskAnalyticsService
from .services.activity import log_activity, recent_activities
from .services.exporting import TaskExportService


@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)
    filter_form = TaskFilterForm(request.user, request.GET)

    if filter_form.is_valid():
        status = filter_form.cleaned_data.get('status')
        priority = filter_form.cleaned_data.get('priority')
        category = filter_form.cleaned_data.get('category')
        search = filter_form.cleaned_data.get('search')

        if status:
            tasks = tasks.filter(status=status)
        if priority:
            tasks = tasks.filter(priority=priority)
        if category:
            tasks = tasks.filter(category=category)
        if search:
            tasks = tasks.filter(
                models.Q(title__icontains=search) | models.Q(description__icontains=search)
            ).distinct()

    context = {
        'tasks': tasks,
        'filter_form': filter_form,
        'total': tasks.count(),
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            log_activity(request.user, 'created', task=task, summary=f'Task "{task.title}" created')
            messages.success(request, f'Task "{task.title}" created successfully.')
            return redirect('tasks:list')
    else:
        form = TaskForm(request.user)
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Create'})


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {'task': task})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST, instance=task)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'updated', task=task, summary=f'Task "{task.title}" updated')
            messages.success(request, f'Task "{task.title}" updated.')
            return redirect('tasks:detail', pk=task.pk)
    else:
        form = TaskForm(request.user, instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Edit', 'task': task})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        title = task.title
        log_activity(request.user, 'deleted', task_title=title, summary=f'Task "{title}" deleted')
        task.delete()
        messages.success(request, f'Task "{title}" deleted.')
        return redirect('tasks:list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required
@require_POST
def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.mark_complete()
    log_activity(request.user, 'completed', task=task, summary=f'Task "{task.title}" completed')
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'message': f'Task "{task.title}" marked complete.'})
    messages.success(request, f'Task "{task.title}" marked as complete.')
    return redirect('tasks:list')


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'tasks/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            log_activity(request.user, 'category_created', task_title=category.name, summary=f'Category "{category.name}" created')
            messages.success(request, f'Category "{category.name}" created.')
            return redirect('tasks:categories')
    else:
        form = CategoryForm()
    return render(request, 'tasks/category_form.html', {'form': form})


@login_required
def task_report(request):
    tasks = Task.objects.filter(user=request.user).select_related('category')
    analytics = TaskAnalyticsService(tasks)
    metrics = analytics.metrics()
    context = {
        'metrics': metrics,
        'priority_breakdown': analytics.priority_breakdown(),
        'status_breakdown': analytics.status_breakdown(),
        'recurrence_breakdown': analytics.recurrence_breakdown(),
        'category_breakdown': analytics.category_breakdown(),
        'due_soon': analytics.due_soon_tasks(),
        'overdue_tasks': analytics.overdue_tasks(),
    }
    return render(request, 'tasks/task_report.html', context)


@login_required
def task_export_csv(request):
    tasks = Task.objects.filter(user=request.user).select_related('category')
    log_activity(request.user, 'exported', summary='Exported tasks as CSV')
    return TaskExportService(tasks).response_csv(filename='smarttasker-tasks.csv')


@login_required
def task_export_json(request):
    tasks = Task.objects.filter(user=request.user).select_related('category')
    log_activity(request.user, 'exported', summary='Exported tasks as JSON')
    return TaskExportService(tasks).response_json(filename='smarttasker-tasks.json')


@login_required
def activity_log(request):
    activities = recent_activities(request.user, limit=30)
    return render(request, 'tasks/activity_log.html', {'activities': activities})
