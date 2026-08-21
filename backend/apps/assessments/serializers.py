from rest_framework import serializers

from .models import Exam, Grade


class ExamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = ["id", "school", "academic_year", "name", "term", "start_date", "end_date"]
        read_only_fields = ["school"]


class GradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = [
            "id",
            "school",
            "exam",
            "student",
            "subject",
            "score",
            "max_score",
            "remarks",
            "entered_by",
        ]
        read_only_fields = ["school", "entered_by"]

    def validate_max_score(self, value):
        if value <= 0:
            raise serializers.ValidationError("Max score must be greater than zero.")
        return value

    def validate(self, attrs):
        score = attrs.get("score", getattr(self.instance, "score", None))
        max_score = attrs.get("max_score", getattr(self.instance, "max_score", None))
        if score is not None and max_score is not None and score > max_score:
            raise serializers.ValidationError({"score": "Score cannot exceed max score."})
        return attrs


class BulkGradeEntrySerializer(serializers.Serializer):
    student = serializers.IntegerField()
    score = serializers.DecimalField(max_digits=6, decimal_places=2)
    remarks = serializers.CharField(required=False, allow_blank=True, default="")


class BulkGradeSerializer(serializers.Serializer):
    exam = serializers.IntegerField()
    section = serializers.IntegerField()
    subject = serializers.IntegerField()
    max_score = serializers.DecimalField(max_digits=6, decimal_places=2, default=100)
    records = BulkGradeEntrySerializer(many=True)

    def validate_max_score(self, value):
        if value <= 0:
            raise serializers.ValidationError("Max score must be greater than zero.")
        return value
