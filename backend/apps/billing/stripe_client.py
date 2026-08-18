"""
Thin wrapper around the Stripe SDK. Every call here is a no-op-safe passthrough
that raises if STRIPE_SECRET_KEY isn't configured — callers decide whether that
means "skip Stripe" (e.g. signup falls back to activating without payment) or
"this is a real error" (e.g. the webhook, which should never fire without keys).
"""

import stripe
from django.conf import settings


def is_configured() -> bool:
    return bool(settings.STRIPE_SECRET_KEY)


def _client() -> stripe.StripeClient:
    return stripe.StripeClient(settings.STRIPE_SECRET_KEY)


def create_customer(*, email: str, name: str) -> "stripe.Customer":
    return _client().v1.customers.create({"email": email, "name": name})


def create_checkout_session(
    *, customer_id: str, price_id: str, success_url: str, cancel_url: str, metadata: dict
) -> "stripe.checkout.Session":
    return _client().v1.checkout.sessions.create(
        {
            "customer": customer_id,
            "mode": "subscription",
            "line_items": [{"price": price_id, "quantity": 1}],
            "success_url": success_url,
            "cancel_url": cancel_url,
            "metadata": metadata,
        }
    )


def retrieve_subscription(subscription_id: str) -> "stripe.Subscription":
    return _client().v1.subscriptions.retrieve(subscription_id)


def create_product_and_price(*, name: str, unit_amount_cents: int, interval: str) -> "stripe.Price":
    client = _client().v1
    product = client.products.create({"name": name})
    return client.prices.create(
        {
            "product": product.id,
            "unit_amount": unit_amount_cents,
            "currency": "usd",
            "recurring": {"interval": interval},
        }
    )


def construct_webhook_event(*, payload: bytes, sig_header: str) -> "stripe.Event":
    return stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
