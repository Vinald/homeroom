from datetime import date

from rest_framework.test import APIClient, APITestCase

from apps.academics.models import AcademicYear, Enrollment, SchoolClass, Section
from apps.accounts.models import StudentProfile, User
from apps.attendance.models import AttendanceRecord
from apps.finance.models import FeeStructure, Invoice


class AssistantPermissionTests(APITestCase):
    def setUp(self):
        self.client = APIClient()

    def test_teacher_is_denied(self):
        teacher = User.objects.create_user(
            email="teacher@aquila.test", password="pass1234", role=User.Role.TEACHER
        )
        self.client.force_authenticate(user=teacher)
        response = self.client.post("/api/v1/assistant/ask/", {"question": "list sections"}, format="json")
        self.assertEqual(response.status_code, 403)


class AssistantQATests(APITestCase):
    def setUp(self):
        self.academic_year = AcademicYear.objects.create(
            name="2026", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31)
        )
        self.school_class = SchoolClass.objects.create(
            academic_year=self.academic_year, name="Grade 9"
        )
        self.section = Section.objects.create(school_class=self.school_class, name="A")

        self.admin = User.objects.create_user(
            email="admin@aquila.test", password="pass1234", role=User.Role.SCHOOL_ADMIN
        )

        student_user = User.objects.create_user(
            email="student@aquila.test", password="pass1234", role=User.Role.STUDENT
        )
        self.student = StudentProfile.objects.create(user=student_user, admission_no="S001")
        Enrollment.objects.create(
            student=self.student,
            section=self.section,
            academic_year=self.academic_year,
            status=Enrollment.Status.ACTIVE,
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.admin)

    def _ask(self, question):
        return self.client.post("/api/v1/assistant/ask/", {"question": question}, format="json")

    def test_unrecognized_question_returns_help(self):
        response = self._ask("what's the weather today")
        self.assertEqual(response.status_code, 200)
        self.assertIn("attendance", response.data["answer"].lower())

    def test_list_sections(self):
        response = self._ask("list sections")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Grade 9-A", response.data["answer"])

    def test_attendance_query(self):
        AttendanceRecord.objects.create(
            student=self.student,
            section=self.section,
            date=date(2026, 3, 1),
            status=AttendanceRecord.Status.PRESENT,
        )
        response = self._ask("what's the attendance for Grade 9-A?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Grade 9-A", response.data["answer"])
        self.assertIn("100.0%", response.data["answer"])

    def test_attendance_below_percent_excludes_good_sections(self):
        AttendanceRecord.objects.create(
            student=self.student,
            section=self.section,
            date=date(2026, 3, 1),
            status=AttendanceRecord.Status.PRESENT,
        )
        response = self._ask("which sections have attendance below 50%?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("No matching sections", response.data["answer"])

    def test_fee_arrears_query(self):
        fee_structure = FeeStructure.objects.create(
            academic_year=self.academic_year,
            name="Term 1 tuition",
            amount=100,
            due_date=date(2026, 3, 1),
        )
        Invoice.objects.create(
            student=self.student,
            fee_structure=fee_structure,
            amount_due=100,
            amount_paid=20,
            status=Invoice.Status.PARTIAL,
            due_date=date(2026, 3, 1),
        )
        response = self._ask("who has outstanding fees?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("80.00 outstanding", response.data["answer"])

    def test_word_that_contains_a_keyword_is_not_misrouted(self):
        """"However" contains "owe" (a fee keyword) as a substring — it must not
        be treated as a fee question, and should fall through to the generic help text."""
        from apps.assistant.service import HELP_TEXT

        response = self._ask("However, how many students do we have?")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["answer"], HELP_TEXT)
