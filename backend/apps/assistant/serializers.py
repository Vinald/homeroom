from rest_framework import serializers


class AssistantQuerySerializer(serializers.Serializer):
    question = serializers.CharField(max_length=2000, allow_blank=False, trim_whitespace=True)
    school = serializers.IntegerField(required=False, help_text="Required for platform_admin Q&A only.")
    pending_action = serializers.JSONField(
        required=False, allow_null=True, help_text="Echoed back from the previous response to continue a flow."
    )
