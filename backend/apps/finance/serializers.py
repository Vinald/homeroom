from rest_framework import serializers

from .models import FeeStructure, Invoice, Payment


class FeeStructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeStructure
        fields = ["id", "school", "academic_year", "school_class", "name", "amount", "due_date", "term"]
        read_only_fields = ["school"]


class InvoiceSerializer(serializers.ModelSerializer):
    amount_due = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    due_date = serializers.DateField(required=False)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "school",
            "student",
            "fee_structure",
            "amount_due",
            "amount_paid",
            "status",
            "due_date",
        ]
        read_only_fields = ["school", "amount_paid", "status"]

    def create(self, validated_data):
        fee_structure = validated_data["fee_structure"]
        validated_data.setdefault("amount_due", fee_structure.amount)
        validated_data.setdefault("due_date", fee_structure.due_date)
        return super().create(validated_data)


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "school", "invoice", "amount", "paid_on", "method", "reference_no", "recorded_by"]
        read_only_fields = ["school", "recorded_by"]

    def validate(self, attrs):
        invoice = attrs.get("invoice") or getattr(self.instance, "invoice", None)
        amount = attrs.get("amount")
        if invoice and amount is not None:
            already_paid = invoice.amount_paid
            if self.instance:
                already_paid -= self.instance.amount
            if already_paid + amount > invoice.amount_due:
                raise serializers.ValidationError(
                    {"amount": "This payment would exceed the invoice's amount due."}
                )
        return attrs


class GenerateInvoicesSerializer(serializers.Serializer):
    fee_structure = serializers.IntegerField()
