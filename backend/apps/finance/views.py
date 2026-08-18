from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.academics.models import Enrollment
from apps.accounts.models import StudentProfile
from apps.core.permissions import IsSchoolAdminOrPlatformAdmin
from apps.core.viewsets import TenantScopedModelViewSet

from .models import FeeStructure, Invoice, Payment
from .permissions import FinancePermission
from .serializers import (
    FeeStructureSerializer,
    GenerateInvoicesSerializer,
    InvoiceSerializer,
    PaymentSerializer,
)


def _target_students(fee_structure):
    enrollments = Enrollment.objects.filter(
        academic_year=fee_structure.academic_year, status=Enrollment.Status.ACTIVE
    )
    if fee_structure.school_class_id:
        enrollments = enrollments.filter(section__school_class_id=fee_structure.school_class_id)
    return StudentProfile.objects.filter(id__in=enrollments.values_list("student_id", flat=True))


def _recompute_invoice(invoice):
    total = invoice.payments.aggregate(total=Sum("amount"))["total"] or 0
    invoice.amount_paid = total
    invoice.recompute_status()
    invoice.save(update_fields=["amount_paid", "status"])


class FeeStructureViewSet(TenantScopedModelViewSet):
    queryset = FeeStructure.objects.all()
    serializer_class = FeeStructureSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]


class InvoiceViewSet(TenantScopedModelViewSet):
    queryset = Invoice.objects.select_related("student__user", "fee_structure")
    serializer_class = InvoiceSerializer
    permission_classes = [FinancePermission]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == user.Role.STUDENT:
            qs = qs.filter(student__user=user)
        return qs

    @action(detail=False, methods=["get"], url_path="me")
    def my_invoices(self, request):
        user = request.user
        if user.role != user.Role.STUDENT:
            raise PermissionDenied("Only students can use this endpoint.")
        invoices = Invoice.objects.filter(student__user=user)
        return Response(InvoiceSerializer(invoices, many=True).data)

    @action(detail=False, methods=["get"], url_path=r"student/(?P<student_id>\d+)")
    def student_invoices(self, request, student_id=None):
        student = get_object_or_404(StudentProfile, pk=student_id)
        user = request.user
        if user.role != user.Role.PLATFORM_ADMIN and student.school_id != user.school_id:
            raise PermissionDenied("That student is not in your school.")
        invoices = Invoice.objects.filter(student=student)
        return Response(InvoiceSerializer(invoices, many=True).data)

    @action(detail=False, methods=["post"])
    def generate(self, request):
        """Generate an invoice for every actively-enrolled student a fee structure applies to."""
        serializer = GenerateInvoicesSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        fee_structure = get_object_or_404(FeeStructure, pk=serializer.validated_data["fee_structure"])

        user = request.user
        if user.role != user.Role.PLATFORM_ADMIN and fee_structure.school_id != user.school_id:
            raise PermissionDenied("That fee structure is not in your school.")

        created = []
        with transaction.atomic():
            for student in _target_students(fee_structure):
                invoice, was_created = Invoice.objects.get_or_create(
                    student=student,
                    fee_structure=fee_structure,
                    defaults={
                        "school_id": fee_structure.school_id,
                        "amount_due": fee_structure.amount,
                        "due_date": fee_structure.due_date,
                    },
                )
                if was_created:
                    created.append(invoice)
        return Response(InvoiceSerializer(created, many=True).data, status=status.HTTP_201_CREATED)


class PaymentViewSet(TenantScopedModelViewSet):
    queryset = Payment.objects.select_related("invoice")
    serializer_class = PaymentSerializer
    permission_classes = [FinancePermission]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == user.Role.STUDENT:
            qs = qs.filter(invoice__student__user=user)
        invoice_id = self.request.query_params.get("invoice")
        if invoice_id:
            qs = qs.filter(invoice_id=invoice_id)
        return qs

    def perform_create(self, serializer):
        invoice = serializer.validated_data["invoice"]
        user = self.request.user
        if user.role != user.Role.PLATFORM_ADMIN and invoice.school_id != user.school_id:
            raise PermissionDenied("That invoice is not in your school.")
        serializer.save(school_id=invoice.school_id, recorded_by=user)
        _recompute_invoice(invoice)

    def perform_update(self, serializer):
        payment = serializer.save()
        _recompute_invoice(payment.invoice)

    def perform_destroy(self, instance):
        invoice = instance.invoice
        instance.delete()
        _recompute_invoice(invoice)


class CollectionReportView(APIView):
    """GET /finance/reports/collection/?fee_structure=<id> — who's paid, who hasn't."""

    permission_classes = [FinancePermission]

    def get(self, request):
        user = request.user
        if user.role == user.Role.STUDENT:
            raise PermissionDenied("Not available to students.")

        invoices = Invoice.objects.select_related("student__user", "fee_structure")
        if user.role == user.Role.PLATFORM_ADMIN:
            school_id = request.query_params.get("school")
            invoices = invoices.filter(school_id=school_id) if school_id else invoices.none()
        else:
            invoices = invoices.filter(school_id=user.school_id)

        fee_structure_id = request.query_params.get("fee_structure")
        if fee_structure_id:
            invoices = invoices.filter(fee_structure_id=fee_structure_id)

        rows = [
            {
                "student_id": inv.student_id,
                "student_name": f"{inv.student.user.first_name} {inv.student.user.last_name}",
                "fee_structure": inv.fee_structure.name,
                "amount_due": inv.amount_due,
                "amount_paid": inv.amount_paid,
                "status": inv.status,
            }
            for inv in invoices
        ]
        total_due = sum((inv.amount_due for inv in invoices), start=0)
        total_paid = sum((inv.amount_paid for inv in invoices), start=0)

        return Response(
            {
                "rows": rows,
                "summary": {
                    "total_due": total_due,
                    "total_paid": total_paid,
                    "total_outstanding": total_due - total_paid,
                },
            }
        )
