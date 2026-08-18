from datetime import datetime, timezone as dt_timezone

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsPlatformAdmin
from apps.tenants.models import School

from . import stripe_client
from .models import PlatformInvoice, Plan, Subscription
from .serializers import PlanSerializer, SignupSerializer, SubscriptionSerializer, SubscriptionUpdateSerializer

STRIPE_STATUS_MAP = {
    "trialing": Subscription.Status.TRIALING,
    "active": Subscription.Status.ACTIVE,
    "past_due": Subscription.Status.PAST_DUE,
    "unpaid": Subscription.Status.PAST_DUE,
    "canceled": Subscription.Status.CANCELLED,
    "incomplete": Subscription.Status.INCOMPLETE,
    "incomplete_expired": Subscription.Status.CANCELLED,
}


def _from_unix(ts):
    return datetime.fromtimestamp(ts, tz=dt_timezone.utc) if ts else None


class PlanListView(APIView):
    """GET /api/v1/plans/ — public pricing catalog, shown on the signup page."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        plans = Plan.objects.filter(is_active=True)
        return Response(PlanSerializer(plans, many=True).data)


class SignupView(APIView):
    """
    POST /api/v1/signup/ — self-serve school signup. Creates the School and its
    first school_admin, then either kicks off a Stripe Checkout session (real
    payment, test mode) or — if Stripe isn't configured yet — activates the
    subscription directly so local dev works without keys.
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        plan: Plan = data["plan"]

        from apps.accounts.models import User

        with transaction.atomic():
            school = School.objects.create(name=data["school_name"], subdomain=data["subdomain"])
            admin_user = User.objects.create(
                email=data["admin_email"],
                first_name=data["admin_first_name"],
                last_name=data.get("admin_last_name", ""),
                role=User.Role.SCHOOL_ADMIN,
                school=school,
            )
            admin_user.set_password(data["admin_password"])
            admin_user.save()
            subscription = Subscription.objects.create(school=school, plan=plan)

            checkout_url = None
            if stripe_client.is_configured() and plan.stripe_price_id:
                customer = stripe_client.create_customer(email=admin_user.email, name=school.name)
                subscription.stripe_customer_id = customer.id
                subscription.save(update_fields=["stripe_customer_id"])

                session = stripe_client.create_checkout_session(
                    customer_id=customer.id,
                    price_id=plan.stripe_price_id,
                    success_url=f"{settings.FRONTEND_URL}/signup/success?session_id={{CHECKOUT_SESSION_ID}}",
                    cancel_url=f"{settings.FRONTEND_URL}/signup?cancelled=1",
                    metadata={"subscription_id": str(subscription.id)},
                )
                checkout_url = session.url
            else:
                # No Stripe configured for this plan yet — don't block local dev/demo signups on it.
                subscription.status = Subscription.Status.ACTIVE
                subscription.save(update_fields=["status"])

        return Response(
            {
                "school": {"id": school.id, "name": school.name, "subdomain": school.subdomain},
                "checkout_url": checkout_url,
            },
            status=status.HTTP_201_CREATED,
        )


class SubscriptionDetailView(APIView):
    """
    GET /api/v1/subscription/ — the caller's own school's subscription (school_admin).
    GET/PATCH /api/v1/schools/{school_id}/subscription/ — platform admin, any school;
    PATCH lets the platform admin manually reassign a plan or override status (comp/cancel).
    """

    def get_permissions(self):
        if self.request.method == "PATCH" or "school_id" in self.kwargs:
            return [IsPlatformAdmin()]
        return [permissions.IsAuthenticated()]

    def _resolve_school(self, request, school_id):
        if school_id is not None:
            return get_object_or_404(School, pk=school_id)
        user = request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            raise ValidationError({"school": "Required for the platform admin."})
        return user.school

    def get(self, request, school_id=None):
        school = self._resolve_school(request, school_id)
        subscription = get_object_or_404(Subscription, school=school)
        return Response(SubscriptionSerializer(subscription).data)

    def patch(self, request, school_id):
        school = self._resolve_school(request, school_id)
        subscription = get_object_or_404(Subscription, school=school)
        serializer = SubscriptionUpdateSerializer(subscription, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SubscriptionSerializer(subscription).data)


class StripeWebhookView(APIView):
    """POST /api/v1/billing/webhook/ — Stripe subscription lifecycle events."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        try:
            event = stripe_client.construct_webhook_event(
                payload=request.body, sig_header=request.META.get("HTTP_STRIPE_SIGNATURE", "")
            )
        except Exception:
            return Response({"detail": "Invalid signature."}, status=status.HTTP_400_BAD_REQUEST)

        handler = getattr(self, f"_handle_{event['type'].replace('.', '_')}", None)
        if handler:
            handler(event["data"]["object"])
        return Response({"received": True})

    def _handle_checkout_session_completed(self, session):
        subscription_id = session.get("metadata", {}).get("subscription_id")
        if not subscription_id:
            return
        subscription = Subscription.objects.filter(pk=subscription_id).first()
        if not subscription:
            return
        subscription.stripe_customer_id = session.get("customer", subscription.stripe_customer_id)
        subscription.stripe_subscription_id = session.get("subscription", "")
        if subscription.stripe_subscription_id:
            stripe_sub = stripe_client.retrieve_subscription(subscription.stripe_subscription_id)
            subscription.status = STRIPE_STATUS_MAP.get(stripe_sub.status, Subscription.Status.ACTIVE)
            subscription.current_period_end = _from_unix(stripe_sub.get("current_period_end"))
        subscription.save()

    def _handle_customer_subscription_updated(self, stripe_sub):
        subscription = Subscription.objects.filter(stripe_subscription_id=stripe_sub["id"]).first()
        if not subscription:
            return
        subscription.status = STRIPE_STATUS_MAP.get(stripe_sub["status"], subscription.status)
        subscription.current_period_end = _from_unix(stripe_sub.get("current_period_end"))
        subscription.save()

    def _handle_customer_subscription_deleted(self, stripe_sub):
        Subscription.objects.filter(stripe_subscription_id=stripe_sub["id"]).update(
            status=Subscription.Status.CANCELLED
        )

    def _handle_invoice_paid(self, invoice):
        subscription = Subscription.objects.filter(stripe_subscription_id=invoice.get("subscription")).first()
        if not subscription:
            return
        PlatformInvoice.objects.update_or_create(
            stripe_invoice_id=invoice["id"],
            defaults={
                "subscription": subscription,
                "amount": (invoice.get("amount_paid") or 0) / 100,
                "status": PlatformInvoice.Status.PAID,
                "issued_at": _from_unix(invoice.get("created")),
                "paid_at": _from_unix(invoice.get("status_transitions", {}).get("paid_at"))
                or _from_unix(invoice.get("created")),
            },
        )

    def _handle_invoice_payment_failed(self, invoice):
        subscription = Subscription.objects.filter(stripe_subscription_id=invoice.get("subscription")).first()
        if not subscription:
            return
        subscription.status = Subscription.Status.PAST_DUE
        subscription.save(update_fields=["status"])
        PlatformInvoice.objects.update_or_create(
            stripe_invoice_id=invoice["id"],
            defaults={
                "subscription": subscription,
                "amount": (invoice.get("amount_due") or 0) / 100,
                "status": PlatformInvoice.Status.OPEN,
                "issued_at": _from_unix(invoice.get("created")),
            },
        )
