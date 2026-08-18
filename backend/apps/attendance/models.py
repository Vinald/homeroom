from django.db import models

from apps.core.models import TenantScopedModel


class AttendanceRecord(TenantScopedModel):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        LATE = "late", "Late"
        EXCUSED = "excused", "Excused"

    student = models.ForeignKey(
        "accounts.StudentProfile", on_delete=models.CASCADE, related_name="attendance_records"
    )
    section = models.ForeignKey(
        "academics.Section", on_delete=models.CASCADE, related_name="attendance_records"
    )
    date = models.DateField()
    status = models.CharField(max_length=16, choices=Status.choices)
    marked_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="attendance_marked"
    )
    remarks = models.CharField(max_length=255, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["student", "date"], name="unique_attendance_per_student_per_day")
        ]
        ordering = ["-date"]

    def __str__(self):
        return f"{self.student} — {self.date} — {self.status}"
