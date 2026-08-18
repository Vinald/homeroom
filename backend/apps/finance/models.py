from django.db import models

from apps.core.models import TenantScopedModel


class FeeStructure(TenantScopedModel):
    academic_year = models.ForeignKey(
        "academics.AcademicYear", on_delete=models.CASCADE, related_name="fee_structures"
    )
    school_class = models.ForeignKey(
        "academics.SchoolClass",
        on_delete=models.CASCADE,
        related_name="fee_structures",
        null=True,
        blank=True,
        help_text="Leave blank for a school-wide fee (applies to every class).",
    )
    name = models.CharField(max_length=128, help_text='e.g. "Term 1 tuition"')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    term = models.CharField(max_length=64, blank=True)

    def __str__(self):
        return f"{self.name} — {self.amount}"


class Invoice(TenantScopedModel):
    class Status(models.TextChoices):
        UNPAID = "unpaid", "Unpaid"
        PARTIAL = "partial", "Partial"
        PAID = "paid", "Paid"

    student = models.ForeignKey(
        "accounts.StudentProfile", on_delete=models.CASCADE, related_name="invoices"
    )
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE, related_name="invoices")
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.UNPAID)
    due_date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "fee_structure"], name="unique_invoice_per_student_per_fee"
            )
        ]

    def recompute_status(self):
        if self.amount_paid <= 0:
            self.status = self.Status.UNPAID
        elif self.amount_paid < self.amount_due:
            self.status = self.Status.PARTIAL
        else:
            self.status = self.Status.PAID

    def __str__(self):
        return f"{self.student} — {self.fee_structure.name} ({self.status})"


class Payment(TenantScopedModel):
    class Method(models.TextChoices):
        CASH = "cash", "Cash"
        BANK = "bank", "Bank transfer"
        MOBILE_MONEY = "mobile_money", "Mobile money"
        CARD = "card", "Card"

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_on = models.DateField()
    method = models.CharField(max_length=16, choices=Method.choices)
    reference_no = models.CharField(max_length=64, blank=True)
    recorded_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="payments_recorded"
    )

    def __str__(self):
        return f"{self.invoice} — {self.amount} ({self.method})"
