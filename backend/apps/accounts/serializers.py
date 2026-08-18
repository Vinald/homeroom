from rest_framework import serializers

from .models import User


class CurrentUserSerializer(serializers.ModelSerializer):
    school_id = serializers.SerializerMethodField()
    school_name = serializers.SerializerMethodField()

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
        ]

    def get_school_id(self, obj):
        return obj.school_id

    def get_school_name(self, obj):
        return obj.school.name if obj.school_id else None
