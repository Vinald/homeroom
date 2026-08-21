from django.db import models

from apps.core.models import TenantScopedModel


class Exam(TenantScopedModel):
    academic_year = models.ForeignKey(
        "academics.AcademicYear", on_delete=models.CASCADE, related_name="exams"
    )
    name = models.CharField(max_length=128, help_text='e.g. "Midterm"')
    term = models.CharField(max_length=64, help_text='e.g. "Term 1"')
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["academic_year", "name"], name="unique_exam_name_per_academic_year"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.academic_year.name})"


class Grade(TenantScopedModel):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="grades")
    student = models.ForeignKey(
        "accounts.StudentProfile", on_delete=models.CASCADE, related_name="grades"
    )
    subject = models.ForeignKey(
        "academics.Subject", on_delete=models.CASCADE, related_name="grades"
    )
    score = models.DecimalField(max_digits=6, decimal_places=2)
    max_score = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    remarks = models.CharField(max_length=255, blank=True)
    entered_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="grades_entered"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "student", "subject"], name="unique_grade_per_exam_student_subject"
            ),
            models.CheckConstraint(
                condition=models.Q(max_score__gt=0), name="grade_max_score_positive"
            ),
        ]

    def __str__(self):
        return f"{self.student} — {self.subject} — {self.exam}: {self.score}/{self.max_score}"
