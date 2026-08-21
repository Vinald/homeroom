from rest_framework import serializers

from .models import School


class SchoolSerializer(serializers.ModelSerializer):
    subscription_status = serializers.SerializerMethodField()
    plan_name = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = School
        fields = [
            "id",
            "name",
            "subdomain",
            "custom_domain",
            "logo",
            "theme_primary_color",
            "theme_secondary_color",
            "is_active",
            "created_at",
            "subscription_status",
            "plan_name",
            "student_count",
        ]

    def get_subscription_status(self, obj):
        subscription = getattr(obj, "subscription", None)
        return subscription.status if subscription else None

    def get_plan_name(self, obj):
        subscription = getattr(obj, "subscription", None)
        return subscription.plan.name if subscription else None

    def get_student_count(self, obj):
        from apps.accounts.models import StudentProfile

        return StudentProfile.objects.filter(school=obj).count()


class MySchoolSerializer(serializers.ModelSerializer):
    """
    Self-service branding for a school admin — deliberately excludes
    `name`/`subdomain`/`is_active` etc., which stay platform-admin-only
    (`SchoolSerializer`/`SchoolViewSet`).
    """

    class Meta:
        model = School
        fields = ["id", "name", "subdomain", "logo", "theme_primary_color", "theme_secondary_color"]
        read_only_fields = ["id", "name", "subdomain"]
