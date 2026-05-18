from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    path('tasks/', views.TaskListCreateView.as_view(), name='task-list'),
    path('tasks/<int:pk>/', views.TaskDetailView.as_view(), name='task-detail'),
    path('tasks/<int:pk>/complete/', views.task_complete_api, name='task-complete'),
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list'),
    path('suggestions/', views.ai_suggestions_api, name='suggestions'),
]
