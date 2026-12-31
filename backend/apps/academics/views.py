from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from apps.core.permissions import IsSchoolAdmin, SchoolStaffReadOnlyOrAdminWrite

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


class AcademicYearViewSet(ModelViewSet):
    """
    Viewset for managing academic years.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of academic years.
    """
    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    permission_classes = [IsSchoolAdmin]


class SchoolClassViewSet(ModelViewSet):
    """
    Viewset for managing school classes.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of school classes.
    """
    queryset = SchoolClass.objects.all()
    serializer_class = SchoolClassSerializer
    permission_classes = [IsSchoolAdmin]

    @action(detail=True, methods=["get", "post"])
    def sections(self, request, pk=None):
        """
        Retrieve or create sections for a school class.
        
        Parameters:
            request (HttpRequest): The HTTP request object.
            pk (int): The ID of the school class.
            
        Returns:
            Response: A JSON response containing the list of sections or a new section.
        """
        school_class = self.get_object()
        if request.method == "POST":
            serializer = SectionSerializer(
                data={**request.data, "school_class": school_class.id}
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=201)

        sections = school_class.sections.all()
        return Response(SectionSerializer(sections, many=True).data)


class SectionViewSet(ModelViewSet):
    """
    Viewset for managing sections.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of sections.
    """
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [IsSchoolAdmin]

    @action(detail=True, methods=["post"], url_path="assign-teacher")
    def assign_teacher(self, request, pk=None):
        """
        Assign a teacher to a section.
        
        Parameters:
            request (HttpRequest): The HTTP request object.
            pk (int): The ID of the section.
            
        Returns:
            Response: A JSON response containing the details of the assigned teacher.
        """
        section = self.get_object()
        serializer = ClassSubjectTeacherSerializer(
            data={**request.data, "section": section.id}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class SubjectViewSet(ModelViewSet):
    """
    Viewset for managing subjects.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of subjects.
    """
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    # Admin-write, but teachers need read access too; they pick a subject
    # when entering grades (see /teacher/grades). Same shape as ExamViewSet.
    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]


class EnrollmentViewSet(ModelViewSet):
    """
    Viewset for managing enrollments.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of enrollments.
    """
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsSchoolAdmin]


class ClassSubjectTeacherViewSet(ModelViewSet):
    """
    Viewset for managing class subject teachers.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of class subject teachers.
    """
    queryset = ClassSubjectTeacher.objects.all()
    serializer_class = ClassSubjectTeacherSerializer
    permission_classes = [IsSchoolAdmin]


class MySectionsView(APIView):
    """
    Sections the current user can act on (take attendance, enter grades,
    etc): a teacher's own assignments, or every section in the school for
    admins. Shared by any teacher-facing feature that needs "my classes".
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        
    Returns:
        Response: A JSON response containing the list of sections.
    """
    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]

    def get(self, request):
        user = request.user
        if user.role == user.Role.TEACHER:
            sections = Section.objects.filter(id__in=teacher_section_ids(user))
        else:
            sections = Section.objects.all()

        sections = sections.select_related("school_class")
        return Response(
            [{"id": s.id, "name": str(s), "school_class": s.school_class.name} for s in sections]
        )


class SectionRosterView(APIView):
    """
    Enrolled students for a section, for building attendance/grade-entry rosters.
    
    Parameters:
        request (HttpRequest): The HTTP request object.
        section_id (int): The ID of the section.
        
    Returns:
        Response: A JSON response containing the list of enrolled students.
    """
    permission_classes = [SchoolStaffReadOnlyOrAdminWrite]

    def get(self, request, section_id):
        section = get_object_or_404(Section, pk=section_id)
        user = request.user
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
