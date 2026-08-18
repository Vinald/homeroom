from django.urls import path

from .views import PlanListView, SignupView, StripeWebhookView, SubscriptionDetailView

urlpatterns = [
    path("plans/", PlanListView.as_view(), name="plan-list"),
    path("signup/", SignupView.as_view(), name="signup"),
    path("billing/webhook/", StripeWebhookView.as_view(), name="stripe-webhook"),
    path("subscription/", SubscriptionDetailView.as_view(), name="my-subscription"),
    path(
        "schools/<int:school_id>/subscription/",
        SubscriptionDetailView.as_view(),
        name="school-subscription",
    ),
]
