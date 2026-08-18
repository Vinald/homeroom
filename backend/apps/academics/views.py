from rest_framework.decorators import action
from rest_framework.response import Response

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


class EnrollmentViewSet(TenantScopedModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer


class ClassSubjectTeacherViewSet(TenantScopedModelViewSet):
    queryset = ClassSubjectTeacher.objects.all()
    serializer_class = ClassSubjectTeacherSerializer
