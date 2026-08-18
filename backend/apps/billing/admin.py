from django.contrib import admin

from .models import PlatformInvoice, Plan, Subscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "price", "billing_interval", "student_limit", "is_active", "stripe_price_id")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("school", "plan", "status", "current_period_end")
    list_filter = ("status", "plan")
    search_fields = ("school__name",)


@admin.register(PlatformInvoice)
class PlatformInvoiceAdmin(admin.ModelAdmin):
    list_display = ("subscription", "amount", "status", "issued_at", "paid_at")
    list_filter = ("status",)
