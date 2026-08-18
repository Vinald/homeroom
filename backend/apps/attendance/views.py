from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.academics.models import Enrollment, Section
from apps.accounts.models import StudentProfile
from apps.core.viewsets import TenantScopedModelViewSet

from .models import AttendanceRecord
from .permissions import AttendancePermission
from .serializers import AttendanceRecordSerializer, BulkAttendanceSerializer


def _teacher_section_ids(user):
    """Sections a teacher is assigned to, either as homeroom or subject teacher."""
    teacher_profile = user.teacher_profile
    homeroom = Section.objects.filter(homeroom_teacher=teacher_profile).values_list("id", flat=True)
    subject = Section.objects.filter(subject_teachers__teacher=teacher_profile).values_list("id", flat=True)
    return set(homeroom) | set(subject)


class AttendanceViewSet(TenantScopedModelViewSet):
    queryset = AttendanceRecord.objects.select_related("student__user", "section")
    serializer_class = AttendanceRecordSerializer
    permission_classes = [AttendancePermission]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if user.role == user.Role.TEACHER:
            qs = qs.filter(section_id__in=_teacher_section_ids(user))
        elif user.role == user.Role.STUDENT:
            qs = qs.filter(student__user=user)

        section_id = self.request.query_params.get("section")
        date = self.request.query_params.get("date")
        if section_id:
            qs = qs.filter(section_id=section_id)
        if date:
            qs = qs.filter(date=date)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        section = serializer.validated_data["section"]
        if user.role == user.Role.TEACHER and section.id not in _teacher_section_ids(user):
            raise PermissionDenied("You are not assigned to this section.")
        school_id = section.school_id if user.role == user.Role.PLATFORM_ADMIN else user.school_id
        serializer.save(school_id=school_id, marked_by=user)

    @action(detail=False, methods=["post"])
    def bulk(self, request):
        """
        Take/edit attendance for a whole section at once:
        {"section": <id>, "date": "2026-08-18", "records": [{"student": <id>, "status": "present", "remarks": ""}]}
        """
        serializer = BulkAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        section = get_object_or_404(Section, pk=serializer.validated_data["section"])
        date = serializer.validated_data["date"]
        records = serializer.validated_data["records"]

        user = request.user
        if user.role != user.Role.PLATFORM_ADMIN and section.school_id != user.school_id:
            raise PermissionDenied("That section is not in your school.")
        if user.role == user.Role.TEACHER and section.id not in _teacher_section_ids(user):
            raise PermissionDenied("You are not assigned to this section.")

        results = []
        with transaction.atomic():
            for entry in records:
                obj, _ = AttendanceRecord.objects.update_or_create(
                    student_id=entry["student"],
                    date=date,
                    defaults={
                        "school_id": section.school_id,
                        "section": section,
                        "status": entry["status"],
                        "remarks": entry.get("remarks", ""),
                        "marked_by": user,
                    },
                )
                results.append(obj)
        return Response(AttendanceRecordSerializer(results, many=True).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="me")
    def my_attendance(self, request):
        user = request.user
        if user.role != user.Role.STUDENT:
            raise PermissionDenied("Only students can use this endpoint.")
        records = AttendanceRecord.objects.filter(student__user=user).order_by("-date")
        return Response(AttendanceRecordSerializer(records, many=True).data)

    @action(detail=False, methods=["get"], url_path=r"student/(?P<student_id>\d+)")
    def student_history(self, request, student_id=None):
        student = get_object_or_404(StudentProfile, pk=student_id)
        user = request.user
        if user.role == user.Role.STUDENT and student.user_id != user.id:
            raise PermissionDenied("You can only view your own attendance.")
        if user.role != user.Role.PLATFORM_ADMIN and student.school_id != user.school_id:
            raise PermissionDenied("That student is not in your school.")

        records = AttendanceRecord.objects.filter(student=student).order_by("-date")
        return Response(AttendanceRecordSerializer(records, many=True).data)

    @action(detail=False, methods=["get"], url_path=r"reports/section/(?P<section_id>\d+)")
    def section_report(self, request, section_id=None):
        section = get_object_or_404(Section, pk=section_id)
        user = request.user
        if user.role == user.Role.STUDENT:
            raise PermissionDenied("Not available to students.")
        if user.role != user.Role.PLATFORM_ADMIN and section.school_id != user.school_id:
            raise PermissionDenied("That section is not in your school.")
        if user.role == user.Role.TEACHER and section.id not in _teacher_section_ids(user):
            raise PermissionDenied("You are not assigned to this section.")

        enrollments = Enrollment.objects.filter(
            section=section, status=Enrollment.Status.ACTIVE
        ).select_related("student__user")

        report = []
        for enrollment in enrollments:
            records = AttendanceRecord.objects.filter(student=enrollment.student, section=section)
            total = records.count()
            present = records.filter(status=AttendanceRecord.Status.PRESENT).count()
            report.append(
                {
                    "student_id": enrollment.student_id,
                    "student_name": f"{enrollment.student.user.first_name} {enrollment.student.user.last_name}",
                    "total_days": total,
                    "present_days": present,
                    "attendance_percent": round(present / total * 100, 1) if total else None,
                }
            )
        return Response(report)

    @action(detail=False, methods=["get"], url_path="my-sections")
    def my_sections(self, request):
        """
        Sections the current user can take/view attendance for: a teacher's
        own assignments, or every section in the school for admins.
        """
        user = request.user
        if user.role == user.Role.STUDENT:
            raise PermissionDenied("Not available to students.")

        if user.role == user.Role.TEACHER:
            sections = Section.objects.filter(id__in=_teacher_section_ids(user))
        elif user.role == user.Role.PLATFORM_ADMIN:
            school_id = request.query_params.get("school")
            sections = Section.objects.filter(school_id=school_id) if school_id else Section.objects.none()
        else:
            sections = Section.objects.filter(school_id=user.school_id)

        sections = sections.select_related("school_class")
        return Response(
            [
                {"id": s.id, "name": str(s), "school_class": s.school_class.name}
                for s in sections
            ]
        )

    @action(detail=False, methods=["get"], url_path=r"section/(?P<section_id>\d+)/roster")
    def roster(self, request, section_id=None):
        section = get_object_or_404(Section, pk=section_id)
        user = request.user
        if user.role == user.Role.STUDENT:
            raise PermissionDenied("Not available to students.")
        if user.role != user.Role.PLATFORM_ADMIN and section.school_id != user.school_id:
            raise PermissionDenied("That section is not in your school.")
        if user.role == user.Role.TEACHER and section.id not in _teacher_section_ids(user):
            raise PermissionDenied("You are not assigned to this section.")

        enrollments = Enrollment.objects.filter(
            section=section, status=Enrollment.Status.ACTIVE
        ).select_related("student__user")
        return Response(
            [
                {
                    "student_id": e.student_id,
                    "name": f"{e.student.user.first_name} {e.student.user.last_name}",
                    "admission_no": e.student.admission_no,
                }
                for e in enrollments
            ]
        )
