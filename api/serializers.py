from rest_framework import serializers
from tasks.models import Task, Category


class CategorySerializer(serializers.ModelSerializer):
    task_count = serializers.IntegerField(source='tasks.count', read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'color', 'task_count')
        read_only_fields = ('id',)


class TaskSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    days_until_deadline = serializers.IntegerField(read_only=True)

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'description', 'priority', 'status',
            'category', 'category_name', 'deadline', 'recurrence',
            'is_overdue', 'days_until_deadline', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def validate_deadline(self, value):
        from django.utils import timezone
        if value and value < timezone.now():
            raise serializers.ValidationError("Deadline cannot be in the past.")
        return value


class TaskCreateSerializer(TaskSerializer):
    """Used for create/update — allows setting category by id."""
    class Meta(TaskSerializer.Meta):
        pass
