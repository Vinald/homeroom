from rest_framework import serializers

from .models import StudentProfile, TeacherProfile, User
from .utils import generate_temp_password, generate_unique_email


class CurrentUserSerializer(serializers.ModelSerializer):
    school_id = serializers.SerializerMethodField()
    school_name = serializers.SerializerMethodField()
    school_subdomain = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "school_id",
            "school_name",
            "school_subdomain",
        ]

    def get_school_id(self, obj):
        return obj.school_id

    def get_school_name(self, obj):
        return obj.school.name if obj.school_id else None

    def get_school_subdomain(self, obj):
        return obj.school.subdomain if obj.school_id else None


class _PersonSerializer(serializers.ModelSerializer):
    """
    Shared shape for StudentSerializer/TeacherSerializer: both wrap a
    User + a one-to-one profile. `id` (from each subclass's Meta.model) is
    the profile's own pk — what other endpoints (Enrollment.student,
    ClassSubjectTeacher.teacher, ...) reference. `user_id` is only for
    cross-referencing auth.
    """

    user_id = serializers.IntegerField(source="user.id", read_only=True)
    email = serializers.EmailField(source="user.email", required=False, allow_blank=True)
    first_name = serializers.CharField(source="user.first_name", required=False, allow_blank=True)
    last_name = serializers.CharField(source="user.last_name", required=False, allow_blank=True)
    is_active = serializers.BooleanField(source="user.is_active", required=False)
    temporary_password = serializers.SerializerMethodField()

    role = None  # set by subclasses to User.Role.STUDENT / .TEACHER

    def get_temporary_password(self, obj):
        return getattr(obj, "_temporary_password", None)

    def validate_email(self, value):
        if not value:
            return value
        qs = User.objects.filter(email=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        user_data = validated_data.pop("user")
        school = self.context["school"]
        first_name = user_data.get("first_name", "")
        last_name = user_data.get("last_name", "")
        email = user_data.get("email") or generate_unique_email(first_name, last_name, school)
        password = generate_temp_password()
        user = User.objects.create_user(
            email=email,
            password=password,
            role=self.role,
            school=school,
            first_name=first_name,
            last_name=last_name,
        )
        profile = self.Meta.model.objects.create(user=user, school=school, **validated_data)
        profile._temporary_password = password
        return profile

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        if user_data:
            for field, value in user_data.items():
                setattr(instance.user, field, value)
            instance.user.save()
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class StudentSerializer(_PersonSerializer):
    role = User.Role.STUDENT

    class Meta:
        model = StudentProfile
        fields = [
            "id",
            "user_id",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "admission_no",
            "date_of_birth",
            "gender",
            "enrollment_date",
            "temporary_password",
        ]


class TeacherSerializer(_PersonSerializer):
    role = User.Role.TEACHER

    class Meta:
        model = TeacherProfile
        fields = [
            "id",
            "user_id",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "phone",
            "hire_date",
            "temporary_password",
        ]
