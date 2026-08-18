from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import SchoolStaffReadOnlyOrAdminWrite
from apps.core.viewsets import TenantScopedModelViewSet

from .models import AcademicYear, ClassSubjectTeacher, Enrollment, SchoolClass, Section, Subject
from .serializers import (
    AcademicYearSerializer,
    ClassSubjectTeacherSerializer,
    EnrollmentSerializer,
    SchoolClassSerializer,
    SectionSerializer,
    SubjectSerializer,
)
from .services import section_roster, teacher_section_ids


class AcademicYearViewSet(TenantScopedModelViewSet):
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer


class SchoolClassViewSet(TenantScopedModelViewSet):
    queryset = SchoolClass.objects.all()
    serializer_class = SchoolClassSerializer

    @action(detail=True, methods=["get", "post"])
    def sections(self, request, pk=None):
        school_class = self.get_object()
        if request.method == "POST":
            serializer = SectionSerializer(
                data={**request.data, "school_class": school_class.id}
            )
            serializer.is_valid(raise_exception=True)
            serializer.save(school_id=school_class.school_id)
            return Response(serializer.data, status=201)

        sections = school_class.sections.all()
        return Response(SectionSerializer(sections, many=True).data)


class SectionViewSet(TenantScopedModelViewSet):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer

    @action(detail=True, methods=["post"], url_path="assign-teacher")
    def assign_teacher(self, request, pk=None):
        section = self.get_object()
        serializer = ClassSubjectTeacherSerializer(
            data={**request.data, "section": section.id}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(school_id=section.school_id)
        return Response(serializer.data, status=201)


class SubjectViewSet(TenantScopedModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    # Admin-write, but teachers need read access too — they pick a subject
    # when entering grades (see /teacher/grades). Same shape as ExamViewSet.
    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]


class EnrollmentViewSet(TenantScopedModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer


class ClassSubjectTeacherViewSet(TenantScopedModelViewSet):
    queryset = ClassSubjectTeacher.objects.all()
    serializer_class = ClassSubjectTeacherSerializer


class MySectionsView(APIView):
    """
    Sections the current user can act on (take attendance, enter grades,
    etc): a teacher's own assignments, or every section in the school for
    admins. Shared by any teacher-facing feature that needs "my classes".
    """

    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]

    def get(self, request):
        user = request.user
        if user.role == user.Role.TEACHER:
            sections = Section.objects.filter(id__in=teacher_section_ids(user))
        elif user.role == user.Role.PLATFORM_ADMIN:
            school_id = request.query_params.get("school")
            sections = Section.objects.filter(school_id=school_id) if school_id else Section.objects.none()
        else:
            sections = Section.objects.filter(school_id=user.school_id)

        sections = sections.select_related("school_class")
        return Response(
            [{"id": s.id, "name": str(s), "school_class": s.school_class.name} for s in sections]
        )


class SectionRosterView(APIView):
    """Enrolled students for a section, for building attendance/grade-entry rosters."""

    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]

    def get(self, request, section_id):
        section = get_object_or_404(Section, pk=section_id)
        user = request.user
        if user.role != user.Role.PLATFORM_ADMIN and section.school_id != user.school_id:
            raise PermissionDenied("That section is not in your school.")
        if user.role == user.Role.TEACHER and section.id not in teacher_section_ids(user):
            raise PermissionDenied("You are not assigned to this section.")

        return Response(
            [
                {
                    "student_id": e.student_id,
                    "name": f"{e.student.user.first_name} {e.student.user.last_name}",
                    "admission_no": e.student.admission_no,
                }
                for e in section_roster(section)
            ]
        )
