from django.test import TestCase, Client
from django.urls import reverse
from .models import CustomUser


class CustomUserModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
        )

    def test_user_str(self):
        self.assertEqual(str(self.user), 'testuser')

    def test_full_name(self):
        self.assertEqual(self.user.full_name, 'Test User')

    def test_full_name_fallback(self):
        user = CustomUser.objects.create_user(username='noname', password='pass')
        self.assertEqual(user.full_name, 'noname')


class RegistrationViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('accounts:register')

    def test_register_get(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/register.html')

    def test_register_post_valid(self):
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(CustomUser.objects.filter(username='newuser').exists())

    def test_register_post_invalid(self):
        data = {'username': '', 'password1': 'pass', 'password2': 'different'}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)


class LoginViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(username='loginuser', password='testpass123')
        self.url = reverse('accounts:login')

    def test_login_get(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_login_valid(self):
        response = self.client.post(self.url, {'username': 'loginuser', 'password': 'testpass123'})
        self.assertEqual(response.status_code, 302)

    def test_login_invalid(self):
        response = self.client.post(self.url, {'username': 'loginuser', 'password': 'wrongpass'})
        self.assertEqual(response.status_code, 200)

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)
