from django.urls import URLPattern, URLResolver, get_resolver, reverse
from rest_framework.test import APITestCase
from rest_framework.views import APIView

from apps.accounts.models import ParentProfile, StudentProfile, TeacherProfile, User


def _api_views(patterns=None, prefix=""):
    """Every DRF view class routed under /api/, with its URL pattern."""
    for p in patterns if patterns is not None else get_resolver().url_patterns:
        if isinstance(p, URLResolver):
            yield from _api_views(p.url_patterns, prefix + str(p.pattern))
        elif isinstance(p, URLPattern):
            cls = getattr(p.callback, "cls", None)
            if cls and issubclass(cls, APIView) and (prefix + str(p.pattern)).startswith("api/"):
                yield prefix + str(p.pattern), cls


class PermissionGuardTests(APITestCase):
    def test_every_api_view_declares_its_permissions(self):
        """
        Falling back to DRF's DEFAULT_PERMISSION_CLASSES (any logged-in user)
        once let students create accounts and edit classes after a refactor
        removed a shared base class. Every view must say who may use it.
        """
        undeclared = sorted(
            {
                f"{route} -> {cls.__name__}"
                for route, cls in _api_views()
                if not any(
                    "permission_classes" in vars(c)
                    for c in cls.__mro__
                    if c.__module__.startswith(("apps.", "rest_framework_simplejwt."))
                )
            }
        )
        self.assertEqual(undeclared, [], "Views relying on the default permission")


class AdminOnlyEndpointTests(APITestCase):
    """Management endpoints are school-admin only; other roles get 403 for reads and writes."""

    ENDPOINTS = [
        "student-list",
        "teacher-list",
        "academic-year-list",
        "class-list",
        "section-list",
        "enrollment-list",
        "class-subject-teacher-list",
        "fee-structure-list",
    ]

    def setUp(self):
        self.admin = User.objects.create_user(email="admin@test.local", password="x", role=User.Role.SCHOOL_ADMIN)
        teacher = User.objects.create_user(email="teacher@test.local", password="x", role=User.Role.TEACHER)
        TeacherProfile.objects.create(user=teacher)
        student = User.objects.create_user(email="student@test.local", password="x", role=User.Role.STUDENT)
        StudentProfile.objects.create(user=student, admission_no="S-1")
        parent = User.objects.create_user(email="parent@test.local", password="x", role=User.Role.PARENT)
        ParentProfile.objects.create(user=parent)
        self.non_admins = [teacher, student, parent]

    def test_non_admins_cannot_read_or_write(self):
        for user in self.non_admins:
            self.client.force_authenticate(user=user)
            for name in self.ENDPOINTS:
                url = reverse(name)
                with self.subTest(role=user.role, endpoint=name):
                    self.assertEqual(self.client.get(url).status_code, 403)
                    self.assertEqual(self.client.post(url, {}).status_code, 403)

    def test_admin_can_read(self):
        self.client.force_authenticate(user=self.admin)
        for name in self.ENDPOINTS:
            with self.subTest(endpoint=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_anonymous_requests_are_rejected(self):
        for name in self.ENDPOINTS:
            with self.subTest(endpoint=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 401)
