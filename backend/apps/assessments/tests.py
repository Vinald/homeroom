from datetime import date

from rest_framework.test import APIClient, APITestCase

from apps.academics.models import AcademicYear, Enrollment, SchoolClass, Section, Subject
from apps.accounts.models import StudentProfile, User
from apps.tenants.models import School

from .models import Exam, Grade


class BulkGradeEnrollmentValidationTests(APITestCase):
    """
    /grades/bulk/ must reject the whole batch if any submitted student
    isn't actively enrolled in the target section, instead of silently
    recording a grade against the wrong (even cross-tenant) student.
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
        self.subject = Subject.objects.create(school=self.school, name="Mathematics", code="MATH")
        self.exam = Exam.objects.create(
            school=self.school,
            academic_year=self.academic_year,
            name="Midterm",
            term="Term 1",
            start_date=date(2026, 3, 1),
            end_date=date(2026, 3, 5),
        )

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

    def _bulk(self, records, max_score=100):
        return self.client.post(
            "/api/v1/grades/bulk/",
            {
                "exam": self.exam.id,
                "section": self.section.id,
                "subject": self.subject.id,
                "max_score": max_score,
                "records": records,
            },
            format="json",
        )

    def test_rejects_student_not_enrolled_in_section(self):
        response = self._bulk([{"student": self.unenrolled_student.id, "score": 80}])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Grade.objects.count(), 0)

    def test_rejects_whole_batch_if_any_student_unenrolled(self):
        response = self._bulk(
            [
                {"student": self.enrolled_student.id, "score": 80},
                {"student": self.unenrolled_student.id, "score": 80},
            ]
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Grade.objects.count(), 0)

    def test_allows_enrolled_student(self):
        response = self._bulk([{"student": self.enrolled_student.id, "score": 80}])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Grade.objects.count(), 1)
        grade = Grade.objects.get()
        self.assertEqual(grade.student_id, self.enrolled_student.id)
        self.assertEqual(grade.subject_id, self.subject.id)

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

        response = self._bulk([{"student": other_student.id, "score": 80}])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Grade.objects.count(), 0)

    def test_score_exceeding_max_score_is_still_rejected(self):
        response = self._bulk([{"student": self.enrolled_student.id, "score": 150}], max_score=100)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Grade.objects.count(), 0)
