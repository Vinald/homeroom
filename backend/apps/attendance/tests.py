from datetime import date

from rest_framework.test import APIClient, APITestCase

from apps.academics.models import AcademicYear, Enrollment, SchoolClass, Section
from apps.accounts.models import StudentProfile, User
from apps.tenants.models import School

from .models import AttendanceRecord


class BulkAttendanceEnrollmentValidationTests(APITestCase):
    """
    /attendance/bulk/ must reject the whole batch if any submitted student
    isn't actively enrolled in the target section, instead of silently
    recording attendance against the wrong (even cross-tenant) student.
    """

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

        self.enrolled_student = self._make_student("enrolled@aquila.test", "S001")
        Enrollment.objects.create(
            school=self.school,
            student=self.enrolled_student,
            section=self.section,
            academic_year=self.academic_year,
            status=Enrollment.Status.ACTIVE,
        )

        self.unenrolled_student = self._make_student("unenrolled@aquila.test", "S002")

        self.client = APIClient()
        self.client.force_authenticate(user=self.admin)

    def _make_student(self, email, admission_no):
        user = User.objects.create_user(
            email=email, password="pass1234", role=User.Role.STUDENT, school=self.school
        )
        return StudentProfile.objects.create(school=self.school, user=user, admission_no=admission_no)

    def _bulk(self, records):
        return self.client.post(
            "/api/v1/attendance/bulk/",
            {"section": self.section.id, "date": "2026-08-18", "records": records},
            format="json",
        )

    def test_rejects_student_not_enrolled_in_section(self):
        response = self._bulk([{"student": self.unenrolled_student.id, "status": "present"}])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(AttendanceRecord.objects.count(), 0)

    def test_rejects_whole_batch_if_any_student_unenrolled(self):
        response = self._bulk(
            [
                {"student": self.enrolled_student.id, "status": "present"},
                {"student": self.unenrolled_student.id, "status": "present"},
            ]
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(AttendanceRecord.objects.count(), 0)

    def test_allows_enrolled_student(self):
        response = self._bulk([{"student": self.enrolled_student.id, "status": "present"}])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(AttendanceRecord.objects.count(), 1)
        record = AttendanceRecord.objects.get()
        self.assertEqual(record.student_id, self.enrolled_student.id)
        self.assertEqual(record.section_id, self.section.id)

    def test_rejects_student_enrolled_in_a_different_section(self):
        other_section = Section.objects.create(school=self.school, school_class=self.school_class, name="B")
        other_student = self._make_student("other-section@aquila.test", "S003")
        Enrollment.objects.create(
            school=self.school,
            student=other_student,
            section=other_section,
            academic_year=self.academic_year,
            status=Enrollment.Status.ACTIVE,
        )

        response = self._bulk([{"student": other_student.id, "status": "present"}])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(AttendanceRecord.objects.count(), 0)

    def test_rejects_student_with_transferred_enrollment(self):
        transferred_student = self._make_student("transferred@aquila.test", "S004")
        Enrollment.objects.create(
            school=self.school,
            student=transferred_student,
            section=self.section,
            academic_year=self.academic_year,
            status=Enrollment.Status.TRANSFERRED,
        )

        response = self._bulk([{"student": transferred_student.id, "status": "present"}])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(AttendanceRecord.objects.count(), 0)
