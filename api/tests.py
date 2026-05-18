from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import CustomUser
from tasks.models import Task, Category


class TaskAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(username='apiuser', password='pass123')
        self.client.force_authenticate(user=self.user)
        self.task = Task.objects.create(
            user=self.user, title='API Task', priority='high', status='todo'
        )

    def test_list_tasks(self):
        response = self.client.get('/api/tasks/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_task(self):
        response = self.client.post('/api/tasks/', {
            'title': 'New API Task',
            'priority': 'medium',
            'status': 'todo',
            'recurrence': 'none',
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New API Task')

    def test_create_task_past_deadline_rejected(self):
        response = self.client.post('/api/tasks/', {
            'title': 'Past Task',
            'priority': 'low',
            'status': 'todo',
            'recurrence': 'none',
            'deadline': (timezone.now() - timedelta(days=1)).isoformat(),
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_task(self):
        response = self.client.get(f'/api/tasks/{self.task.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'API Task')

    def test_update_task(self):
        response = self.client.patch(f'/api/tasks/{self.task.pk}/', {'title': 'Updated'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated')

    def test_delete_task(self):
        response = self.client.delete(f'/api/tasks/{self.task.pk}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_complete_task_api(self):
        response = self.client.post(f'/api/tasks/{self.task.pk}/complete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.STATUS_DONE)

    def test_complete_already_done(self):
        self.task.mark_complete()
        response = self.client.post(f'/api/tasks/{self.task.pk}/complete/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filter_by_status(self):
        Task.objects.create(user=self.user, title='Done', status='done', priority='low')
        response = self.client.get('/api/tasks/?status=done')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['title'], 'Done')

    def test_cannot_access_other_users_task(self):
        other = CustomUser.objects.create_user(username='other2', password='pass')
        other_task = Task.objects.create(user=other, title='Other', priority='low')
        response = self.client.get(f'/api/tasks/{other_task.pk}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthenticated_rejected(self):
        self.client.force_authenticate(user=None)
        response = self.client.get('/api/tasks/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class CategoryAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(username='catapi', password='pass123')
        self.client.force_authenticate(user=self.user)

    def test_create_category(self):
        response = self.client.post('/api/categories/', {'name': 'Work', 'color': '#ff0000'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_list_categories(self):
        Category.objects.create(user=self.user, name='Personal')
        response = self.client.get('/api/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)


class AISuggestionsAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = CustomUser.objects.create_user(username='aiapi', password='pass123')
        self.client.force_authenticate(user=self.user)

    def test_suggestions_endpoint(self):
        Task.objects.create(user=self.user, title='Urgent', priority='critical', status='todo')
        response = self.client.get('/api/suggestions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)
        self.assertIn('score', response.data[0])
        self.assertIn('reason', response.data[0])

    def test_suggestions_excludes_done(self):
        Task.objects.create(user=self.user, title='Done', priority='high', status='done')
        response = self.client.get('/api/suggestions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
