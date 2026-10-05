from rest_framework import serializers

from .models import AcademicYear, ClassSubjectTeacher, Enrollment, SchoolClass, Section, Subject


class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicYear
        fields = ["id", "name", "start_date", "end_date", "is_current"]


class SchoolClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolClass
        fields = ["id", "academic_year", "name"]


class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ["id", "school_class", "name", "homeroom_teacher"]


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ["id", "name", "code"]


class ClassSubjectTeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassSubjectTeacher
        fields = ["id", "section", "subject", "teacher"]


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "section",
            "academic_year",
            "enrolled_on",
            "status",
        ]
        read_only_fields = ["enrolled_on"]
