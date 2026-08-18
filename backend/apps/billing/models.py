from django.db import models

from apps.core.models import AuditModel


class Plan(AuditModel):
    """Platform-level subscription tier. Not school-scoped — this is our catalog, not a school's data."""

    class Interval(models.TextChoices):
        MONTHLY = "monthly", "Monthly"
        YEARLY = "yearly", "Yearly"

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=50, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_interval = models.CharField(max_length=10, choices=Interval.choices, default=Interval.MONTHLY)
    student_limit = models.PositiveIntegerField(null=True, blank=True, help_text="Null means unlimited.")
    features = models.JSONField(default=list, blank=True)
    stripe_price_id = models.CharField(
        max_length=100, blank=True, help_text="Set by `manage.py sync_stripe_plans` once Stripe keys are configured."
    )
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "price"]

    def __str__(self):
        return self.name


class Subscription(AuditModel):
    """
    A school's relationship to the platform, distinct from `finance.Invoice`
    (a school's invoice to *its own* students) — this is our revenue, not theirs.
    """

    class Status(models.TextChoices):
        INCOMPLETE = "incomplete", "Incomplete"
        TRIALING = "trialing", "Trialing"
        ACTIVE = "active", "Active"
        PAST_DUE = "past_due", "Past due"
        CANCELLED = "cancelled", "Cancelled"

    school = models.OneToOneField("tenants.School", on_delete=models.CASCADE, related_name="subscription")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.INCOMPLETE)
    current_period_end = models.DateTimeField(null=True, blank=True)
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    stripe_subscription_id = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.school.name} — {self.plan.name} ({self.status})"


class PlatformInvoice(AuditModel):
    """
    An invoice Stripe issued *us* for a school's subscription — deliberately
    named apart from `finance.Invoice` to keep the two billing relationships
    (ours vs. the school's own fee collection) unambiguous.
    """

    class Status(models.TextChoices):
        PAID = "paid", "Paid"
        OPEN = "open", "Open"
        VOID = "void", "Void"

    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name="invoices")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    stripe_invoice_id = models.CharField(max_length=100, blank=True)
    issued_at = models.DateTimeField()
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-issued_at"]

    def __str__(self):
        return f"Invoice #{self.pk} — {self.subscription.school.name}"
