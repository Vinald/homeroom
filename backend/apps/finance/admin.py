from django.contrib import admin

from .models import FeeStructure, Invoice, Payment


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("name", "amount", "academic_year", "school_class", "due_date")
    list_filter = ("academic_year", "school")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("student", "fee_structure", "amount_due", "amount_paid", "status", "due_date")
    list_filter = ("status", "fee_structure", "school")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("invoice", "amount", "paid_on", "method", "recorded_by")
    list_filter = ("method", "school")
