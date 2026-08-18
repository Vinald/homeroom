from rest_framework import serializers

from .models import AcademicYear, ClassSubjectTeacher, Enrollment, SchoolClass, Section, Subject


class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicYear
        fields = ["id", "school", "name", "start_date", "end_date", "is_current"]
        read_only_fields = ["school"]


class SchoolClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolClass
        fields = ["id", "school", "academic_year", "name"]
        read_only_fields = ["school"]


class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ["id", "school", "school_class", "name", "homeroom_teacher"]
        read_only_fields = ["school"]


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ["id", "school", "name", "code"]
        read_only_fields = ["school"]


class ClassSubjectTeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassSubjectTeacher
        fields = ["id", "school", "section", "subject", "teacher"]
        read_only_fields = ["school"]


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = [
            "id",
            "school",
            "student",
            "section",
            "academic_year",
            "enrolled_on",
            "status",
        ]
        read_only_fields = ["school", "enrolled_on"]
