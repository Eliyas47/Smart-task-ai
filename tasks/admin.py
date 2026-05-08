from django.contrib import admin
from .models import Task, Category, TaskActivity


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'priority', 'status', 'deadline', 'is_overdue', 'created_at')
    list_filter = ('status', 'priority', 'recurrence')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at', 'completed_at')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'color')


@admin.register(TaskActivity)
class TaskActivityAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'action', 'task_title', 'summary')
    list_filter = ('action', 'created_at')
    search_fields = ('task_title', 'summary', 'user__username')
    readonly_fields = ('created_at',)
