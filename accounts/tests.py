from django.test import TestCase
from django.urls import reverse

from .models import User


class AuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ind1', password='Testpass123!', role=User.Roles.INDUSTRIALIST, email='i@example.com')
        self.officer = User.objects.create_user(username='off1', password='Testpass123!', role=User.Roles.OFFICER, email='o@example.com')

    def test_login_page(self):
        res = self.client.get(reverse('accounts:login'))
        self.assertEqual(res.status_code, 200)

    def test_dashboard_redirect_industrialist(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse('accounts:dashboard_redirect'))
        self.assertEqual(res.status_code, 302)
        self.assertIn('/dashboard/industrialist/', res.url)

    def test_role_protection(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse('accounts:officer_dashboard'))
        self.assertEqual(res.status_code, 302)  # redirected away
