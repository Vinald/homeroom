from django.db.models import Avg, Count, F, Q, Sum
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.models import Grade
from apps.attendance.models import AttendanceRecord
from apps.finance.models import Invoice
from apps.tenants.models import School

from .permissions import IsSchoolAdminOrPlatformAdmin


class DashboardSummaryView(APIView):
    """
    GET /api/v1/dashboard/summary/ — school-wide attendance %, grade average,
    and fee collection, for the school admin's own school (or ?school=<id>
    for the platform admin). Scoped to the current academic year where one
    is marked `is_current`; falls back to all records otherwise.
    """

    permission_classes = [IsSchoolAdminOrPlatformAdmin]

    def get(self, request):
        user = request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            school_id = request.query_params.get("school")
            if not school_id:
                raise ValidationError({"school": "Required for the platform admin."})
            school = School.objects.filter(pk=school_id).first()
            if not school:
                raise ValidationError({"school": "No school with that id."})
        else:
            school = user.school

        attendance = AttendanceRecord.objects.filter(school=school)
        current_attendance = attendance.filter(section__school_class__academic_year__is_current=True)
        if current_attendance.exists():
            attendance = current_attendance
        total_days = attendance.count()
        present_days = attendance.filter(status=AttendanceRecord.Status.PRESENT).count()

        trend_rows = list(
            attendance.values("date")
            .annotate(total=Count("id"), present=Count("id", filter=Q(status=AttendanceRecord.Status.PRESENT)))
            .order_by("-date")[:30]
        )
        attendance_trend = [
            {
                "date": row["date"],
                "percent": round(row["present"] / row["total"] * 100, 1) if row["total"] else None,
            }
            for row in reversed(trend_rows)
        ]

        attendance_breakdown = [
            {"status": row["status"], "count": row["count"]}
            for row in attendance.values("status").annotate(count=Count("id")).order_by("status")
        ]

        grades = Grade.objects.filter(school=school, max_score__gt=0)
        current_grades = grades.filter(exam__academic_year__is_current=True)
        if current_grades.exists():
            grades = current_grades
        grade_average = grades.aggregate(avg=Avg(F("score") / F("max_score") * 100))["avg"]

        invoices = Invoice.objects.filter(school=school)
        totals = invoices.aggregate(total_due=Sum("amount_due"), total_paid=Sum("amount_paid"))
        total_due = totals["total_due"] or 0
        total_paid = totals["total_paid"] or 0

        return Response(
            {
                "attendance_percent": round(present_days / total_days * 100, 1) if total_days else None,
                "attendance_trend": attendance_trend,
                "attendance_breakdown": attendance_breakdown,
                "grade_average": round(grade_average, 1) if grade_average is not None else None,
                "fee_collection": {
                    "total_due": total_due,
                    "total_paid": total_paid,
                    "total_outstanding": total_due - total_paid,
                    "collection_percent": (
                        round(total_paid / total_due * 100, 1) if total_due else None
                    ),
                },
            }
        )
