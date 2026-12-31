from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import User


class LoginThrottleTests(APITestCase):
    def setUp(self):
        cache.clear()
        User.objects.create_user(email="admin@test.local", password="correct-password", role=User.Role.SCHOOL_ADMIN)

    def test_login_succeeds_with_valid_credentials(self):
        res = self.client.post(reverse("auth-login"), {"email": "admin@test.local", "password": "correct-password"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)

    def test_repeated_failed_logins_are_throttled(self):
        url = reverse("auth-login")
        for _ in range(10):
            res = self.client.post(url, {"email": "admin@test.local", "password": "wrong"})
            self.assertEqual(res.status_code, 401)
        res = self.client.post(url, {"email": "admin@test.local", "password": "correct-password"})
        self.assertEqual(res.status_code, 429)
