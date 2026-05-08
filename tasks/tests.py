from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from accounts.models import CustomUser
from .models import Task, Category


class TaskModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='taskuser', password='pass123')
        self.task = Task.objects.create(
            user=self.user,
            title='Test Task',
            priority=Task.PRIORITY_HIGH,
            status=Task.STATUS_TODO,
        )

    def test_task_str(self):
        self.assertEqual(str(self.task), 'Test Task')

    def test_is_overdue_no_deadline(self):
        self.assertFalse(self.task.is_overdue)

    def test_is_overdue_past_deadline(self):
        self.task.deadline = timezone.now() - timedelta(days=1)
        self.task.save()
        self.assertTrue(self.task.is_overdue)

    def test_is_overdue_future_deadline(self):
        self.task.deadline = timezone.now() + timedelta(days=1)
        self.task.save()
        self.assertFalse(self.task.is_overdue)

    def test_is_overdue_done_task(self):
        self.task.deadline = timezone.now() - timedelta(days=1)
        self.task.status = Task.STATUS_DONE
        self.task.save()
        self.assertFalse(self.task.is_overdue)

    def test_mark_complete(self):
        self.task.mark_complete()
        self.assertEqual(self.task.status, Task.STATUS_DONE)
        self.assertIsNotNone(self.task.completed_at)

    def test_days_until_deadline(self):
        self.task.deadline = timezone.now() + timedelta(days=5)
        self.task.save()
        self.assertEqual(self.task.days_until_deadline, 5)

    def test_next_occurrence_weekly(self):
        self.task.deadline = timezone.now() + timedelta(days=7)
        self.task.recurrence = Task.RECURRENCE_WEEKLY
        self.task.save()
        nxt = self.task.next_occurrence()
        self.assertIsNotNone(nxt)
        diff = nxt - self.task.deadline
        self.assertEqual(diff.days, 7)

    def test_next_occurrence_no_deadline(self):
        self.assertIsNone(self.task.next_occurrence())


class CategoryModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='catuser', password='pass123')

    def test_category_str(self):
        cat = Category.objects.create(user=self.user, name='Work')
        self.assertEqual(str(cat), 'Work')

    def test_unique_category_per_user(self):
        Category.objects.create(user=self.user, name='Work')
        with self.assertRaises(Exception):
            Category.objects.create(user=self.user, name='Work')


class TaskViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(username='viewuser', password='pass123')
        self.client.login(username='viewuser', password='pass123')
        self.task = Task.objects.create(
            user=self.user,
            title='View Test Task',
            priority=Task.PRIORITY_MEDIUM,
        )

    def test_task_list_view(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'View Test Task')

    def test_task_create_get(self):
        response = self.client.get(reverse('tasks:create'))
        self.assertEqual(response.status_code, 200)

    def test_task_create_post(self):
        response = self.client.post(reverse('tasks:create'), {
            'title': 'New Task',
            'priority': 'medium',
            'status': 'todo',
            'recurrence': 'none',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(title='New Task', user=self.user).exists())

    def test_task_detail_view(self):
        response = self.client.get(reverse('tasks:detail', args=[self.task.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'View Test Task')

    def test_task_edit_view(self):
        response = self.client.post(reverse('tasks:edit', args=[self.task.pk]), {
            'title': 'Updated Task',
            'priority': 'high',
            'status': 'in_progress',
            'recurrence': 'none',
        })
        self.assertEqual(response.status_code, 302)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Updated Task')

    def test_task_complete(self):
        response = self.client.post(reverse('tasks:complete', args=[self.task.pk]))
        self.assertEqual(response.status_code, 302)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.STATUS_DONE)

    def test_task_delete(self):
        response = self.client.post(reverse('tasks:delete', args=[self.task.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_task_list_filter_by_status(self):
        Task.objects.create(user=self.user, title='Done Task', status='done', priority='low')
        response = self.client.get(reverse('tasks:list') + '?status=done')
        self.assertContains(response, 'Done Task')
        self.assertNotContains(response, 'View Test Task')

    def test_task_search_filter(self):
        Task.objects.create(user=self.user, title='Unique Search Term', priority='low')
        response = self.client.get(reverse('tasks:list') + '?search=Unique+Search')
        self.assertContains(response, 'Unique Search Term')
        self.assertNotContains(response, 'View Test Task')

    def test_task_list_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.status_code, 302)

    def test_cannot_access_other_users_task(self):
        other = CustomUser.objects.create_user(username='other', password='pass123')
        other_task = Task.objects.create(user=other, title='Other Task', priority='low')
        response = self.client.get(reverse('tasks:detail', args=[other_task.pk]))
        self.assertEqual(response.status_code, 404)
