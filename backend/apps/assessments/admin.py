from django.contrib import admin

from .models import Exam, Grade


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("name", "term", "academic_year", "start_date", "end_date")
    list_filter = ("academic_year", "school")


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "exam", "score", "max_score", "entered_by")
    list_filter = ("exam", "subject", "school")
