from django.db import models

from apps.core.models import TenantScopedModel


class AcademicYear(TenantScopedModel):
    name = models.CharField(max_length=32, help_text='e.g. "2026/2027"')
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["school", "name"], name="unique_academic_year_per_school")
        ]

    def __str__(self):
        return f"{self.name} ({self.school.name})"


class SchoolClass(TenantScopedModel):
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name="classes")
    name = models.CharField(max_length=64, help_text='e.g. "Grade 9"')

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["academic_year", "name"], name="unique_class_name_per_academic_year"
            )
        ]
        verbose_name_plural = "school classes"

    def __str__(self):
        return f"{self.name} — {self.academic_year.name}"


class Section(TenantScopedModel):
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, related_name="sections")
    name = models.CharField(max_length=32, help_text='e.g. "A"')
    homeroom_teacher = models.ForeignKey(
        "accounts.TeacherProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="homeroom_sections",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["school_class", "name"], name="unique_section_name_per_class")
        ]

    def __str__(self):
        return f"{self.school_class.name}-{self.name}"


class Subject(TenantScopedModel):
    name = models.CharField(max_length=128)
    code = models.CharField(max_length=16)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["school", "code"], name="unique_subject_code_per_school")
        ]

    def __str__(self):
        return f"{self.code} — {self.name}"


class ClassSubjectTeacher(TenantScopedModel):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="subject_teachers")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="class_assignments")
    teacher = models.ForeignKey(
        "accounts.TeacherProfile", on_delete=models.CASCADE, related_name="subject_assignments"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["section", "subject"], name="unique_teacher_per_section_subject"
            )
        ]

    def __str__(self):
        return f"{self.teacher} teaches {self.subject} to {self.section}"


class Enrollment(TenantScopedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        TRANSFERRED = "transferred", "Transferred"
        GRADUATED = "graduated", "Graduated"

    student = models.ForeignKey(
        "accounts.StudentProfile", on_delete=models.CASCADE, related_name="enrollments"
    )
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="enrollments")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_on = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "academic_year"], name="unique_enrollment_per_student_per_year"
            )
        ]

    def __str__(self):
        return f"{self.student} in {self.section} ({self.academic_year.name})"
