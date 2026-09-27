from datetime import date

from rest_framework.test import APIClient, APITestCase

from apps.academics.models import AcademicYear, Enrollment, SchoolClass, Section
from apps.accounts.models import StudentProfile, User
from apps.attendance.models import AttendanceRecord
from apps.billing.models import Plan
from apps.finance.models import FeeStructure, Invoice
from apps.tenants.models import School


class AssistantPermissionTests(APITestCase):
    def setUp(self):
        self.school = School.objects.create(name="Aquila School", subdomain="aquila")
        self.client = APIClient()

    def test_teacher_is_denied(self):
        teacher = User.objects.create_user(
            email="teacher@aquila.test", password="pass1234", role=User.Role.TEACHER, school=self.school
        )
        self.client.force_authenticate(user=teacher)
        response = self.client.post("/api/v1/assistant/ask/", {"question": "list sections"}, format="json")
        self.assertEqual(response.status_code, 403)


class AssistantQATests(APITestCase):
    def setUp(self):
        self.school = School.objects.create(name="Aquila School", subdomain="aquila")
        self.academic_year = AcademicYear.objects.create(
            school=self.school, name="2026", start_date=date(2026, 1, 1), end_date=date(2026, 12, 31)
        )
        self.school_class = SchoolClass.objects.create(
            school=self.school, academic_year=self.academic_year, name="Grade 9"
        )
        self.section = Section.objects.create(school=self.school, school_class=self.school_class, name="A")

        self.admin = User.objects.create_user(
            email="admin@aquila.test", password="pass1234", role=User.Role.SCHOOL_ADMIN, school=self.school
        )

        student_user = User.objects.create_user(
            email="student@aquila.test", password="pass1234", role=User.Role.STUDENT, school=self.school
        )
        self.student = StudentProfile.objects.create(school=self.school, user=student_user, admission_no="S001")
        Enrollment.objects.create(
            school=self.school,
            student=self.student,
            section=self.section,
            academic_year=self.academic_year,
            status=Enrollment.Status.ACTIVE,
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.admin)

    def _ask(self, question, pending_action=None):
        payload = {"question": question}
        if pending_action is not None:
            payload["pending_action"] = pending_action
        return self.client.post("/api/v1/assistant/ask/", payload, format="json")

    def test_unrecognized_question_returns_help(self):
        response = self._ask("what's the weather today")
        self.assertEqual(response.status_code, 200)
        self.assertIn("attendance", response.data["answer"].lower())
        self.assertIsNone(response.data["pending_action"])

    def test_list_sections(self):
        response = self._ask("list sections")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Grade 9-A", response.data["answer"])

    def test_attendance_query(self):
        AttendanceRecord.objects.create(
            school=self.school,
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
            school=self.school,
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
            school=self.school,
            academic_year=self.academic_year,
            name="Term 1 tuition",
            amount=100,
            due_date=date(2026, 3, 1),
        )
        Invoice.objects.create(
            school=self.school,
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

    def test_school_admin_cannot_create_school(self):
        response = self._ask("create a school")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Only platform admins", response.data["answer"])
        self.assertIsNone(response.data["pending_action"])
        self.assertFalse(School.objects.filter(subdomain="sneaky").exists())

    def test_school_admin_cannot_continue_a_crafted_pending_action(self):
        """
        Even if a school_admin crafts a pending_action payload directly (skipping the
        legitimate start-of-flow trigger), the role check must still apply.
        """
        response = self._ask(
            "sneaky", pending_action={"type": "create_school", "fields": {"name": "Sneaky School"}}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Only platform admins", response.data["answer"])
        self.assertFalse(School.objects.filter(name="Sneaky School").exists())

    def test_word_that_contains_a_keyword_is_not_misrouted(self):
        """"However" contains "owe" (a fee keyword) as a substring — it must not
        be treated as a fee question, and should fall through to the generic help text."""
        from apps.assistant.service import HELP_TEXT

        response = self._ask("However, how many students do we have?")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["answer"], HELP_TEXT)

    def test_create_school_trigger_substring_does_not_hijack_a_real_question(self):
        """"add school fees" contains the create-school trigger "add school" as a
        substring — a real fee question must still be answered as one."""
        response = self._ask("How do I add school fees for this term?")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Only platform admins", response.data["answer"])
        self.assertIsNone(response.data["pending_action"])
        self.assertIn("outstanding fees", response.data["answer"].lower())


class AssistantCreateSchoolTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="platform@homeroom.test", password="pass1234", role=User.Role.PLATFORM_ADMIN
        )
        # Plans are seeded by a data migration (apps/billing/migrations/0002_seed_plans.py) —
        # reuse whichever one the assistant would actually pick, rather than creating a duplicate.
        self.plan = Plan.objects.filter(is_active=True).order_by("order", "price").first()
        self.client = APIClient()
        self.client.force_authenticate(user=self.admin)

    def _ask(self, question, pending_action=None):
        payload = {"question": question}
        if pending_action is not None:
            payload["pending_action"] = pending_action
        return self.client.post("/api/v1/assistant/ask/", payload, format="json")

    def _run_full_flow(self, name="Nova Academy", subdomain_answer="Nova Academy", email="admin@nova.test"):
        start = self._ask("create a school")
        step2 = self._ask(name, pending_action=start.data["pending_action"])
        step3 = self._ask(subdomain_answer, pending_action=step2.data["pending_action"])
        step4 = self._ask("Priya", pending_action=step3.data["pending_action"])
        step5 = self._ask(email, pending_action=step4.data["pending_action"])
        return start, step2, step3, step4, step5

    def test_full_create_school_flow(self):
        start = self._ask("create a school")
        self.assertEqual(start.status_code, 200)
        self.assertIn("name", start.data["answer"].lower())
        self.assertEqual(start.data["pending_action"]["type"], "create_school")

        step2 = self._ask("Nova Academy", pending_action=start.data["pending_action"])
        self.assertEqual(step2.status_code, 200)
        self.assertIn("subdomain", step2.data["answer"].lower())
        self.assertEqual(step2.data["pending_action"]["fields"]["name"], "Nova Academy")

        step3 = self._ask("Nova Academy", pending_action=step2.data["pending_action"])
        self.assertEqual(step3.status_code, 200)
        self.assertIn("admin", step3.data["answer"].lower())
        self.assertEqual(step3.data["pending_action"]["fields"]["subdomain"], "nova-academy")

        step4 = self._ask("Priya", pending_action=step3.data["pending_action"])
        self.assertEqual(step4.status_code, 200)
        self.assertIn("email", step4.data["answer"].lower())

        step5 = self._ask("admin@nova.test", pending_action=step4.data["pending_action"])
        self.assertEqual(step5.status_code, 200)
        self.assertIn("Created school", step5.data["answer"])
        self.assertIn("admin@nova.test", step5.data["answer"])
        self.assertIsNone(step5.data["pending_action"])

        school = School.objects.get(name="Nova Academy")
        self.assertEqual(school.subdomain, "nova-academy")

    def test_create_school_also_creates_admin_user_and_subscription(self):
        *_, step5 = self._run_full_flow()
        self.assertIsNone(step5.data["pending_action"])

        school = School.objects.get(name="Nova Academy")
        admin_user = User.objects.get(email="admin@nova.test")
        self.assertEqual(admin_user.role, User.Role.SCHOOL_ADMIN)
        self.assertEqual(admin_user.school_id, school.id)
        self.assertTrue(admin_user.has_usable_password())
        self.assertEqual(school.subscription.plan_id, self.plan.id)

    def test_cancel_mid_flow(self):
        start = self._ask("create a school")
        response = self._ask("cancel", pending_action=start.data["pending_action"])
        self.assertEqual(response.status_code, 200)
        self.assertIn("cancelled", response.data["answer"].lower())
        self.assertIsNone(response.data["pending_action"])

    def test_duplicate_subdomain_reprompts_without_losing_name(self):
        School.objects.create(name="Existing", subdomain="taken")

        pending = {"type": "create_school", "fields": {"name": "New School"}}
        response = self._ask("taken", pending_action=pending)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["pending_action"]["type"], "create_school")
        self.assertEqual(response.data["pending_action"]["fields"], {"name": "New School"})
        self.assertNotIn("subdomain", response.data["pending_action"]["fields"])

    def test_duplicate_admin_email_reprompts_for_email(self):
        User.objects.create_user(email="taken@nova.test", password="pass1234", role=User.Role.SCHOOL_ADMIN)

        pending = {
            "type": "create_school",
            "fields": {"name": "New School", "subdomain": "new-school", "admin_first_name": "Priya"},
        }
        response = self._ask("taken@nova.test", pending_action=pending)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["pending_action"]["fields"],
            {"name": "New School", "subdomain": "new-school", "admin_first_name": "Priya"},
        )
        self.assertNotIn("admin_email", response.data["pending_action"]["fields"])
