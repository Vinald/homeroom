from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import (
    ExamViewSet,
    GradeViewSet,
    MyReportCardPdfView,
    MyReportCardView,
    ReportCardPdfView,
    ReportCardView,
)

router = SimpleRouter()
router.register("exams", ExamViewSet, basename="exam")
router.register("grades", GradeViewSet, basename="grade")

urlpatterns = router.urls + [
    path("report-cards/me/", MyReportCardView.as_view(), name="my-report-card"),
    path("report-cards/me/export/", MyReportCardPdfView.as_view(), name="my-report-card-export"),
    path("report-cards/student/<int:student_id>/", ReportCardView.as_view(), name="report-card"),
    path(
        "report-cards/student/<int:student_id>/export/",
        ReportCardPdfView.as_view(),
        name="report-card-export",
    ),
]
