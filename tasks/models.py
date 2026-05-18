from django.db import models
from django.conf import settings
from django.utils import timezone
import math


class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='categories')
    color = models.CharField(max_length=7, default='#6c757d')  # hex color

    class Meta:
        verbose_name_plural = 'categories'
        unique_together = ('name', 'user')
        ordering = ['name']

    def __str__(self):
        return self.name


class Task(models.Model):
    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_CRITICAL = 'critical'

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_MEDIUM, 'Medium'),
        (PRIORITY_HIGH, 'High'),
        (PRIORITY_CRITICAL, 'Critical'),
    ]

    STATUS_TODO = 'todo'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_DONE = 'done'

    STATUS_CHOICES = [
        (STATUS_TODO, 'To Do'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_DONE, 'Done'),
    ]

    RECURRENCE_NONE = 'none'
    RECURRENCE_DAILY = 'daily'
    RECURRENCE_WEEKLY = 'weekly'
    RECURRENCE_MONTHLY = 'monthly'

    RECURRENCE_CHOICES = [
        (RECURRENCE_NONE, 'None'),
        (RECURRENCE_DAILY, 'Daily'),
        (RECURRENCE_WEEKLY, 'Weekly'),
        (RECURRENCE_MONTHLY, 'Monthly'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_TODO)
    deadline = models.DateTimeField(null=True, blank=True)
    recurrence = models.CharField(max_length=10, choices=RECURRENCE_CHOICES, default=RECURRENCE_NONE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        if self.deadline and self.status != self.STATUS_DONE:
            return timezone.now() > self.deadline
        return False

    @property
    def days_until_deadline(self):
        if self.deadline:
            delta = self.deadline - timezone.now()
            seconds = delta.total_seconds()
            if seconds <= 0:
                return 0
            return math.ceil(seconds / 86400)
        return None

    def mark_complete(self):
        self.status = self.STATUS_DONE
        self.completed_at = timezone.now()
        self.save()

    def next_occurrence(self):
        """Return the next deadline for recurring tasks after completion."""
        if not self.deadline or self.recurrence == self.RECURRENCE_NONE:
            return None
        if self.recurrence == self.RECURRENCE_DAILY:
            return self.deadline + timezone.timedelta(days=1)
        if self.recurrence == self.RECURRENCE_WEEKLY:
            return self.deadline + timezone.timedelta(weeks=1)
        if self.recurrence == self.RECURRENCE_MONTHLY:
            # Approximate: add 30 days
            return self.deadline + timezone.timedelta(days=30)
        return None


class TaskActivity(models.Model):
    ACTION_CREATED = 'created'
    ACTION_UPDATED = 'updated'
    ACTION_COMPLETED = 'completed'
    ACTION_DELETED = 'deleted'
    ACTION_CATEGORY_CREATED = 'category_created'
    ACTION_EXPORTED = 'exported'

    ACTION_CHOICES = [
        (ACTION_CREATED, 'Created'),
        (ACTION_UPDATED, 'Updated'),
        (ACTION_COMPLETED, 'Completed'),
        (ACTION_DELETED, 'Deleted'),
        (ACTION_CATEGORY_CREATED, 'Category Created'),
        (ACTION_EXPORTED, 'Exported'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='task_activities')
    task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    task_title = models.CharField(max_length=255)
    action = models.CharField(max_length=32, choices=ACTION_CHOICES)
    summary = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_action_display()}: {self.task_title}'
