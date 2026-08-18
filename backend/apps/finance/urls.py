from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import CollectionReportView, FeeStructureViewSet, InvoiceViewSet, PaymentViewSet

router = SimpleRouter()
router.register("fee-structures", FeeStructureViewSet, basename="fee-structure")
router.register("invoices", InvoiceViewSet, basename="invoice")
router.register("payments", PaymentViewSet, basename="payment")

urlpatterns = router.urls + [
    path("finance/reports/collection/", CollectionReportView.as_view(), name="collection-report"),
]
