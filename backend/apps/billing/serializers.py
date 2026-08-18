from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from apps.tenants.models import School

from .models import Plan, Subscription


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "name", "slug", "price", "billing_interval", "student_limit", "features"]


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)
    school_name = serializers.CharField(source="school.name", read_only=True)

    class Meta:
        model = Subscription
        fields = [
            "id",
            "school",
            "school_name",
            "plan",
            "status",
            "current_period_end",
            "created_at",
        ]
        read_only_fields = ["school", "created_at"]


class SubscriptionUpdateSerializer(serializers.ModelSerializer):
    """Platform-admin-only: manually reassign a plan or override status (comp/cancel)."""

    class Meta:
        model = Subscription
        fields = ["plan", "status"]


class SignupSerializer(serializers.Serializer):
    school_name = serializers.CharField(max_length=255)
    subdomain = serializers.SlugField(max_length=63)
    admin_first_name = serializers.CharField(max_length=150)
    admin_last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    admin_email = serializers.EmailField()
    admin_password = serializers.CharField(write_only=True)
    plan = serializers.SlugField()

    def validate_subdomain(self, value):
        if School.objects.filter(subdomain=value).exists():
            raise serializers.ValidationError("That subdomain is already taken.")
        return value

    def validate_admin_email(self, value):
        from apps.accounts.models import User

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with that email already exists.")
        return value

    def validate_admin_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages))
        return value

    def validate_plan(self, value):
        plan = Plan.objects.filter(slug=value, is_active=True).first()
        if not plan:
            raise serializers.ValidationError("Unknown or inactive plan.")
        return plan
