from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.task_list, name='list'),
    path('create/', views.task_create, name='create'),
    path('report/', views.task_report, name='report'),
    path('activity/', views.activity_log, name='activity'),
    path('export/csv/', views.task_export_csv, name='export_csv'),
    path('export/json/', views.task_export_json, name='export_json'),
    path('<int:pk>/', views.task_detail, name='detail'),
    path('<int:pk>/edit/', views.task_edit, name='edit'),
    path('<int:pk>/delete/', views.task_delete, name='delete'),
    path('<int:pk>/complete/', views.task_complete, name='complete'),
    path('categories/', views.category_list, name='categories'),
    path('categories/create/', views.category_create, name='category_create'),
]
