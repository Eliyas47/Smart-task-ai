from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from accounts.models import CustomUser
from tasks.models import Task
from .ai_engine import score_task, get_suggestions


class AIEngineTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(username='aiuser', password='pass123')

    def _make_task(self, **kwargs):
        defaults = {'user': self.user, 'title': 'Task', 'priority': 'medium', 'status': 'todo', 'recurrence': 'none'}
        defaults.update(kwargs)
        return Task.objects.create(**defaults)

    def test_done_task_scores_zero(self):
        task = self._make_task(status='done')
        self.assertEqual(score_task(task), 0)

    def test_overdue_task_scores_high(self):
        task = self._make_task(
            priority='critical',
            deadline=timezone.now() - timedelta(days=1),
        )
        score = score_task(task)
        self.assertGreater(score, 80)

    def test_critical_priority_scores_higher_than_low(self):
        low = self._make_task(priority='low', title='Low')
        critical = self._make_task(priority='critical', title='Critical')
        self.assertGreater(score_task(critical), score_task(low))

    def test_get_suggestions_excludes_done(self):
        self._make_task(title='Active', priority='high')
        self._make_task(title='Done', status='done')
        tasks = Task.objects.filter(user=self.user)
        suggestions = get_suggestions(tasks)
        titles = [t.title for t, _, _ in suggestions]
        self.assertIn('Active', titles)
        self.assertNotIn('Done', titles)

    def test_get_suggestions_top_n(self):
        for i in range(10):
            self._make_task(title=f'Task {i}')
        tasks = Task.objects.filter(user=self.user)
        suggestions = get_suggestions(tasks, top_n=3)
        self.assertLessEqual(len(suggestions), 3)

    def test_suggestions_sorted_by_score(self):
        self._make_task(title='Low', priority='low')
        self._make_task(title='Critical', priority='critical', deadline=timezone.now() + timedelta(hours=2))
        tasks = Task.objects.filter(user=self.user)
        suggestions = get_suggestions(tasks)
        scores = [s for _, s, _ in suggestions]
        self.assertEqual(scores, sorted(scores, reverse=True))


class DashboardViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(username='dashuser', password='pass123')
        self.client.login(username='dashuser', password='pass123')

    def test_dashboard_loads(self):
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard/index.html')

    def test_dashboard_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_shows_stats(self):
        Task.objects.create(user=self.user, title='T1', priority='high', status='done')
        Task.objects.create(user=self.user, title='T2', priority='medium', status='todo')
        response = self.client.get(reverse('dashboard:index'))
        self.assertContains(response, '2')  # total tasks
