from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.academics.models import ClassSubjectTeacher, Section, Subject
from apps.accounts.models import StudentProfile
from apps.attendance.models import AttendanceRecord
from apps.core.permissions import SchoolStaffReadOnlyOrAdminWrite
from apps.core.viewsets import TenantScopedModelViewSet

from .models import Exam, Grade
from .permissions import GradePermission
from .serializers import BulkGradeSerializer, ExamSerializer, GradeSerializer


def _teacher_subject_ids(user):
    """Subjects a teacher teaches, in any section."""
    return set(
        ClassSubjectTeacher.objects.filter(teacher=user.teacher_profile).values_list(
            "subject_id", flat=True
        )
    )


class ExamViewSet(TenantScopedModelViewSet):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer
    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]


class GradeViewSet(TenantScopedModelViewSet):
    queryset = Grade.objects.select_related("student__user", "subject", "exam")
    serializer_class = GradeSerializer
    permission_classes = [GradePermission]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if user.role == user.Role.TEACHER:
            qs = qs.filter(subject_id__in=_teacher_subject_ids(user))
        elif user.role == user.Role.STUDENT:
            qs = qs.filter(student__user=user)

        exam_id = self.request.query_params.get("exam")
        subject_id = self.request.query_params.get("subject")
        if exam_id:
            qs = qs.filter(exam_id=exam_id)
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        subject = serializer.validated_data["subject"]
        if user.role == user.Role.TEACHER and subject.id not in _teacher_subject_ids(user):
            raise PermissionDenied("You do not teach this subject.")
        school_id = subject.school_id if user.role == user.Role.PLATFORM_ADMIN else user.school_id
        serializer.save(school_id=school_id, entered_by=user)

    @action(detail=False, methods=["post"])
    def bulk(self, request):
        """
        Enter/edit grades for a whole section's subject on one exam at once:
        {"exam": <id>, "section": <id>, "subject": <id>, "max_score": 100,
         "records": [{"student": <id>, "score": 78, "remarks": ""}]}
        """
        serializer = BulkGradeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        exam = get_object_or_404(Exam, pk=data["exam"])
        section = get_object_or_404(Section, pk=data["section"])
        subject = get_object_or_404(Subject, pk=data["subject"])
        max_score = data["max_score"]
        records = data["records"]

        user = request.user
        if user.role != user.Role.PLATFORM_ADMIN and section.school_id != user.school_id:
            raise PermissionDenied("That section is not in your school.")
        if user.role == user.Role.TEACHER and not ClassSubjectTeacher.objects.filter(
            section=section, subject=subject, teacher=user.teacher_profile
        ).exists():
            raise PermissionDenied("You do not teach this subject for this section.")

        for record in records:
            if record["score"] > max_score:
                raise ValidationError(f"Score for student {record['student']} exceeds max score.")

        results = []
        with transaction.atomic():
            for record in records:
                obj, _ = Grade.objects.update_or_create(
                    exam=exam,
                    student_id=record["student"],
                    subject=subject,
                    defaults={
                        "school_id": section.school_id,
                        "score": record["score"],
                        "max_score": max_score,
                        "remarks": record.get("remarks", ""),
                        "entered_by": user,
                    },
                )
                results.append(obj)
        return Response(GradeSerializer(results, many=True).data, status=status.HTTP_200_OK)


def _build_report_card(student, academic_year_id=None):
    grades = Grade.objects.filter(student=student).select_related("exam", "subject")
    attendance = AttendanceRecord.objects.filter(student=student)
    if academic_year_id:
        grades = grades.filter(exam__academic_year_id=academic_year_id)

    exams = {}
    for grade in grades:
        exam_entry = exams.setdefault(
            grade.exam_id, {"exam": grade.exam.name, "term": grade.exam.term, "subjects": []}
        )
        exam_entry["subjects"].append(
            {"subject": grade.subject.name, "score": grade.score, "max_score": grade.max_score}
        )

    total_days = attendance.count()
    present_days = attendance.filter(status=AttendanceRecord.Status.PRESENT).count()

    return {
        "student_id": student.id,
        "student_name": f"{student.user.first_name} {student.user.last_name}",
        "exams": list(exams.values()),
        "attendance": {
            "total_days": total_days,
            "present_days": present_days,
            "attendance_percent": round(present_days / total_days * 100, 1) if total_days else None,
        },
    }


class ReportCardView(APIView):
    """
    GET /report-cards/student/{id}/?academic_year=<id> — grades per exam/subject
    plus an attendance summary for that academic year, computed on demand.
    """

    permission_classes = [GradePermission]

    def get(self, request, student_id):
        student = get_object_or_404(StudentProfile, pk=student_id)
        user = request.user
        if user.role == user.Role.STUDENT and student.user_id != user.id:
            raise PermissionDenied("You can only view your own report card.")
        if user.role != user.Role.PLATFORM_ADMIN and student.school_id != user.school_id:
            raise PermissionDenied("That student is not in your school.")
        # Teacher scoping here is school-level, not subject-level — same
        # simplification as attendance's student-history lookup (see
        # PHASE2_CHECKLIST.md notes): any teacher can look up any student's
        # report within their own school; writing grades is still locked
        # to subjects they actually teach (see perform_create/bulk above).

        academic_year_id = request.query_params.get("academic_year")
        return Response(_build_report_card(student, academic_year_id))


class MyReportCardView(APIView):
    """GET /report-cards/me/?academic_year=<id> — the current student's own report card."""

    permission_classes = [GradePermission]

    def get(self, request):
        user = request.user
        if user.role != user.Role.STUDENT:
            raise PermissionDenied("Only students can use this endpoint.")
        academic_year_id = request.query_params.get("academic_year")
        return Response(_build_report_card(user.student_profile, academic_year_id))
