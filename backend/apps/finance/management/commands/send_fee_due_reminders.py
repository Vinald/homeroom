from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.core.notifications import notify_fee_due
from apps.finance.models import Invoice


class Command(BaseCommand):
    help = (
        "Email every parent linked to a student with an unpaid/partially-paid invoice due "
        "within --days-ahead days (including already-overdue ones). Run manually or on a "
        "schedule (e.g. a daily cron) — there's no background scheduler wired up yet."
    )

    def add_arguments(self, parser):
        parser.add_argument("--days-ahead", type=int, default=7)

    def handle(self, *args, **options):
        cutoff = timezone.localdate() + timedelta(days=options["days_ahead"])
        invoices = Invoice.objects.filter(
            status__in=[Invoice.Status.UNPAID, Invoice.Status.PARTIAL], due_date__lte=cutoff
        ).select_related("student__user", "fee_structure")

        for invoice in invoices:
            notify_fee_due(invoice)

        self.stdout.write(self.style.SUCCESS(f"Sent {invoices.count()} fee-due reminder(s)."))
