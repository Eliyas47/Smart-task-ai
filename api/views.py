from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from tasks.models import Task, Category
from dashboard.ai_engine import get_suggestions
from .serializers import TaskSerializer, TaskCreateSerializer, CategorySerializer


class TaskListCreateView(generics.ListCreateAPIView):
    """GET /api/tasks/ — list tasks with optional filters. POST — create a task."""
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TaskCreateSerializer
        return TaskSerializer

    def get_queryset(self):
        qs = Task.objects.filter(user=self.request.user)
        status_filter = self.request.query_params.get('status')
        priority = self.request.query_params.get('priority')
        category = self.request.query_params.get('category')
        search = self.request.query_params.get('search')

        if status_filter:
            qs = qs.filter(status=status_filter)
        if priority:
            qs = qs.filter(priority=priority)
        if category:
            qs = qs.filter(category_id=category)
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search)).distinct()
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/PATCH/DELETE /api/tasks/<pk>/"""
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)


class CategoryListCreateView(generics.ListCreateAPIView):
    """GET /api/categories/ — list categories. POST — create one."""
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def task_complete_api(request, pk):
    """POST /api/tasks/<pk>/complete/ — mark a task as done."""
    try:
        task = Task.objects.get(pk=pk, user=request.user)
    except Task.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

    if task.status == Task.STATUS_DONE:
        return Response({'detail': 'Task already completed.'}, status=status.HTTP_400_BAD_REQUEST)

    task.mark_complete()
    return Response(TaskSerializer(task).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ai_suggestions_api(request):
    """GET /api/suggestions/ — return AI-ranked task suggestions."""
    tasks = Task.objects.filter(user=request.user).exclude(status='done')
    suggestions = get_suggestions(tasks)
    data = [
        {
            'task': TaskSerializer(task).data,
            'score': score,
            'reason': reason,
        }
        for task, score, reason in suggestions
    ]
    return Response(data)
