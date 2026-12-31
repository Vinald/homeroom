import re
from urllib.parse import parse_qsl, urlsplit

from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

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


@override_settings(FRONTEND_URL="https://school.example", SCHOOL_DOMAIN="aquila.local")
class PasswordResetTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            email="parent@example.com", password="old-password-123", role=User.Role.PARENT, first_name="Sarah"
        )

    def _request(self, email):
        return self.client.post(reverse("auth-password-reset"), {"email": email})

    def _link_params(self):
        body = mail.outbox[-1].body
        link = re.search(r"https://school\.example/reset-password\?\S+", body).group(0)
        return dict(parse_qsl(urlsplit(link).query))

    def test_request_emails_a_reset_link(self):
        res = self._request("Parent@Example.com")
        self.assertEqual(res.status_code, 204)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["parent@example.com"])
        self.assertEqual(set(self._link_params()), {"uid", "token"})

    def test_unknown_email_gets_the_same_response_and_no_mail(self):
        res = self._request("nobody@example.com")
        self.assertEqual(res.status_code, 204)
        self.assertEqual(len(mail.outbox), 0)

    def test_auto_generated_school_addresses_are_skipped(self):
        User.objects.create_user(email="amara.nakato@aquila.local", password="x-password-123", role=User.Role.STUDENT)
        self.assertEqual(self._request("amara.nakato@aquila.local").status_code, 204)
        self.assertEqual(len(mail.outbox), 0)

    def test_confirm_sets_new_password_and_revokes_sessions(self):
        refresh = RefreshToken.for_user(self.user)
        self._request(self.user.email)
        params = self._link_params()
        res = self.client.post(reverse("auth-password-reset-confirm"), {**params, "new_password": "brand-new-pass-456"})
        self.assertEqual(res.status_code, 204)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("brand-new-pass-456"))
        res = self.client.post(reverse("auth-token-refresh"), {"refresh": str(refresh)})
        self.assertEqual(res.status_code, 401)

    def test_link_works_only_once(self):
        self._request(self.user.email)
        params = self._link_params()
        url = reverse("auth-password-reset-confirm")
        self.assertEqual(self.client.post(url, {**params, "new_password": "brand-new-pass-456"}).status_code, 204)
        res = self.client.post(url, {**params, "new_password": "another-pass-789"})
        self.assertEqual(res.status_code, 400)

    def test_invalid_token_is_rejected(self):
        self._request(self.user.email)
        params = {**self._link_params(), "token": "not-a-real-token"}
        res = self.client.post(reverse("auth-password-reset-confirm"), {**params, "new_password": "brand-new-pass-456"})
        self.assertEqual(res.status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("old-password-123"))

    def test_weak_password_is_rejected(self):
        self._request(self.user.email)
        res = self.client.post(reverse("auth-password-reset-confirm"), {**self._link_params(), "new_password": "12345"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("new_password", res.data)

    def test_requests_are_throttled(self):
        for _ in range(5):
            self.assertEqual(self._request("nobody@example.com").status_code, 204)
        self.assertEqual(self._request("nobody@example.com").status_code, 429)
