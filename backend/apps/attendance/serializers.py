from rest_framework import serializers

from .models import AttendanceRecord


class AttendanceRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceRecord
        fields = ["id", "school", "student", "section", "date", "status", "marked_by", "remarks"]
        read_only_fields = ["school", "marked_by"]


class BulkAttendanceEntrySerializer(serializers.Serializer):
    student = serializers.IntegerField()
    status = serializers.ChoiceField(choices=AttendanceRecord.Status.choices)
    remarks = serializers.CharField(required=False, allow_blank=True, default="")


class BulkAttendanceSerializer(serializers.Serializer):
    section = serializers.IntegerField()
    date = serializers.DateField()
    records = BulkAttendanceEntrySerializer(many=True)
