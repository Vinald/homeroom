from django.core.management.base import BaseCommand, CommandError

from apps.billing import stripe_client
from apps.billing.models import Plan


class Command(BaseCommand):
    help = (
        "Create a Stripe Product+Price for every active Plan missing a stripe_price_id, "
        "and save the price id back onto the Plan. Requires STRIPE_SECRET_KEY to be set."
    )

    def handle(self, *args, **options):
        if not stripe_client.is_configured():
            raise CommandError("STRIPE_SECRET_KEY is not set — add it to backend/.env first.")

        plans = Plan.objects.filter(is_active=True, stripe_price_id="")
        if not plans:
            self.stdout.write("Nothing to do — every active plan already has a stripe_price_id.")
            return

        for plan in plans:
            price = stripe_client.create_product_and_price(
                name=plan.name,
                unit_amount_cents=int(plan.price * 100),
                interval="year" if plan.billing_interval == Plan.Interval.YEARLY else "month",
            )
            plan.stripe_price_id = price.id
            plan.save(update_fields=["stripe_price_id"])
            self.stdout.write(self.style.SUCCESS(f"{plan.name}: {price.id}"))
