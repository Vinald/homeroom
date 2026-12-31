import re
from urllib.parse import parse_qsl, urlsplit

from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import ParentProfile, StudentProfile, User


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


class PeopleManagementTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(email="admin@test.local", password="x", role=User.Role.SCHOOL_ADMIN)
        self.client.force_authenticate(user=self.admin)

    @override_settings(SCHOOL_DOMAIN="aquila.local")
    def test_admin_creates_student_with_generated_email_and_temporary_password(self):
        res = self.client.post(reverse("student-list"), {"first_name": "Amara", "last_name": "Nakato", "admission_no": "A-1"})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["email"], "amara.nakato@aquila.local")
        user = User.objects.get(email="amara.nakato@aquila.local")
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertTrue(user.check_password(res.data["temporary_password"]))

    def test_admin_creates_teacher(self):
        res = self.client.post(reverse("teacher-list"), {"email": "t@test.local", "first_name": "James", "phone": "0700"})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(User.objects.get(email="t@test.local").role, User.Role.TEACHER)

    def test_duplicate_email_is_rejected(self):
        res = self.client.post(reverse("teacher-list"), {"email": "admin@test.local", "first_name": "Dup"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("email", res.data)

    def test_csv_import_reports_created_rows_and_errors(self):
        csv_text = (
            "email,first_name,last_name,admission_no,date_of_birth,gender\n"
            "a@test.local,Amara,Nakato,A-1,2012-03-04,Female\n"
            "b@test.local,Brian,Okello,A-1,,Male\n"  # duplicate admission number
            "c@test.local,Grace,Atim,A-3,not-a-date,Female\n"
        )
        upload = SimpleUploadedFile("students.csv", csv_text.encode(), content_type="text/csv")
        res = self.client.post(reverse("student-import-csv"), {"file": upload}, format="multipart")
        self.assertEqual(res.status_code, 207)
        self.assertEqual([r["email"] for r in res.data["created"]], ["a@test.local"])
        self.assertEqual(sorted(e["row"] for e in res.data["errors"]), [3, 4])
        self.assertEqual(StudentProfile.objects.count(), 1)

    def test_csv_import_requires_a_file(self):
        self.assertEqual(self.client.post(reverse("student-import-csv"), {}, format="multipart").status_code, 400)


class ParentAndSessionTests(APITestCase):
    def setUp(self):
        self.parent = User.objects.create_user(email="p@test.local", password="secret-pass-1", role=User.Role.PARENT)
        profile = ParentProfile.objects.create(user=self.parent)
        mine = User.objects.create_user(email="mine@test.local", password="x", role=User.Role.STUDENT)
        other = User.objects.create_user(email="other@test.local", password="x", role=User.Role.STUDENT)
        self.child = StudentProfile.objects.create(user=mine, admission_no="C-1")
        StudentProfile.objects.create(user=other, admission_no="C-2")
        profile.children.add(self.child)

    def test_parent_sees_only_their_children(self):
        self.client.force_authenticate(user=self.parent)
        res = self.client.get(reverse("parent-my-children"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual([c["id"] for c in res.data], [self.child.id])

    def test_children_endpoint_is_parents_only(self):
        self.client.force_authenticate(user=self.child.user)
        self.assertEqual(self.client.get(reverse("parent-my-children")).status_code, 403)

    def test_me_returns_the_current_user(self):
        self.client.force_authenticate(user=self.parent)
        res = self.client.get(reverse("auth-me"))
        self.assertEqual((res.data["email"], res.data["role"]), ("p@test.local", "parent"))

    def test_logout_revokes_the_refresh_token(self):
        refresh = RefreshToken.for_user(self.parent)
        self.client.force_authenticate(user=self.parent)
        self.assertEqual(self.client.post(reverse("auth-logout"), {"refresh": str(refresh)}).status_code, 205)
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.post(reverse("auth-token-refresh"), {"refresh": str(refresh)}).status_code, 401)
