import csv
import io
from datetime import date
from decimal import Decimal

from django.urls import reverse
from rest_framework.test import APITestCase

from apps.academics.models import AcademicYear, Enrollment, SchoolClass, Section
from apps.accounts.models import ParentProfile, StudentProfile, TeacherProfile, User

from .models import FeeStructure, Invoice


def make_user(email, role):
    return User.objects.create_user(email=email, password="x", role=role, first_name=email.split("@")[0].title())


class FinanceTestBase(APITestCase):
    def setUp(self):
        self.admin = make_user("admin@test.local", User.Role.SCHOOL_ADMIN)
        self.teacher = make_user("teacher@test.local", User.Role.TEACHER)
        TeacherProfile.objects.create(user=self.teacher)

        year = AcademicYear.objects.create(name="2026/2027", start_date=date(2026, 9, 1), end_date=date(2027, 7, 31), is_current=True)
        grade9 = SchoolClass.objects.create(academic_year=year, name="Grade 9")
        grade8 = SchoolClass.objects.create(academic_year=year, name="Grade 8")
        sec9 = Section.objects.create(school_class=grade9, name="A")
        sec8 = Section.objects.create(school_class=grade8, name="A")

        self.alice = StudentProfile.objects.create(user=make_user("alice@test.local", User.Role.STUDENT), admission_no="S-1")
        self.bob = StudentProfile.objects.create(user=make_user("bob@test.local", User.Role.STUDENT), admission_no="S-2")
        self.carol = StudentProfile.objects.create(user=make_user("carol@test.local", User.Role.STUDENT), admission_no="S-3")
        self.dan = StudentProfile.objects.create(user=make_user("dan@test.local", User.Role.STUDENT), admission_no="S-4")
        Enrollment.objects.create(student=self.alice, section=sec9, academic_year=year)
        Enrollment.objects.create(student=self.bob, section=sec9, academic_year=year)
        Enrollment.objects.create(student=self.carol, section=sec8, academic_year=year)
        Enrollment.objects.create(student=self.dan, section=sec9, academic_year=year, status=Enrollment.Status.TRANSFERRED)

        self.parent = make_user("parent@test.local", User.Role.PARENT)
        ParentProfile.objects.create(user=self.parent).children.add(self.alice)

        self.fee = FeeStructure.objects.create(
            academic_year=year, school_class=grade9, name="Term 1 tuition", amount=Decimal("1000.00"), due_date=date(2026, 10, 1)
        )
        self.alice_invoice = Invoice.objects.create(student=self.alice, fee_structure=self.fee, amount_due=Decimal("1000.00"), due_date=self.fee.due_date)
        self.bob_invoice = Invoice.objects.create(student=self.bob, fee_structure=self.fee, amount_due=Decimal("1000.00"), due_date=self.fee.due_date)

    def pay(self, invoice, amount):
        return self.client.post(
            reverse("payment-list"),
            {"invoice": invoice.id, "amount": amount, "paid_on": "2026-09-20", "method": "mobile_money"},
        )


class InvoiceGenerationTests(FinanceTestBase):
    def test_generates_for_active_students_in_the_class_only_and_is_idempotent(self):
        Invoice.objects.all().delete()
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(reverse("invoice-generate"), {"fee_structure": self.fee.id})
        self.assertEqual(res.status_code, 201)
        # Grade 9 active students only: not Carol (Grade 8) or Dan (transferred).
        self.assertEqual({r["student"] for r in res.data}, {self.alice.id, self.bob.id})
        self.assertTrue(all(Decimal(r["amount_due"]) == Decimal("1000.00") for r in res.data))
        again = self.client.post(reverse("invoice-generate"), {"fee_structure": self.fee.id})
        self.assertEqual(again.data, [])
        self.assertEqual(Invoice.objects.count(), 2)

    def test_school_wide_fee_covers_every_class(self):
        self.fee.school_class = None
        self.fee.save()
        Invoice.objects.all().delete()
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(reverse("invoice-generate"), {"fee_structure": self.fee.id})
        self.assertEqual({r["student"] for r in res.data}, {self.alice.id, self.bob.id, self.carol.id})


class PaymentTests(FinanceTestBase):
    def test_payments_update_invoice_balance_and_status(self):
        self.client.force_authenticate(user=self.admin)
        res = self.pay(self.alice_invoice, "400.00")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["recorded_by"], self.admin.id)
        self.alice_invoice.refresh_from_db()
        self.assertEqual((self.alice_invoice.amount_paid, self.alice_invoice.status), (Decimal("400.00"), Invoice.Status.PARTIAL))

        second = self.pay(self.alice_invoice, "600.00")
        self.alice_invoice.refresh_from_db()
        self.assertEqual(self.alice_invoice.status, Invoice.Status.PAID)

        self.client.delete(reverse("payment-detail", args=[second.data["id"]]))
        self.alice_invoice.refresh_from_db()
        self.assertEqual((self.alice_invoice.amount_paid, self.alice_invoice.status), (Decimal("400.00"), Invoice.Status.PARTIAL))

    def test_overpayment_is_rejected(self):
        self.client.force_authenticate(user=self.admin)
        self.pay(self.alice_invoice, "900.00")
        res = self.pay(self.alice_invoice, "200.00")
        self.assertEqual(res.status_code, 400)
        self.assertIn("amount", res.data)

    def test_editing_a_payment_recomputes_the_invoice(self):
        self.client.force_authenticate(user=self.admin)
        payment_id = self.pay(self.alice_invoice, "1000.00").data["id"]
        self.client.patch(reverse("payment-detail", args=[payment_id]), {"amount": "250.00"})
        self.alice_invoice.refresh_from_db()
        self.assertEqual((self.alice_invoice.amount_paid, self.alice_invoice.status), (Decimal("250.00"), Invoice.Status.PARTIAL))

    def test_only_admins_record_payments(self):
        for user in (self.alice.user, self.parent, self.teacher):
            self.client.force_authenticate(user=user)
            with self.subTest(role=user.role):
                self.assertEqual(self.pay(self.alice_invoice, "100.00").status_code, 403)


class InvoiceVisibilityTests(FinanceTestBase):
    def test_student_sees_only_their_own_invoices(self):
        self.client.force_authenticate(user=self.alice.user)
        res = self.client.get(reverse("invoice-list"))
        self.assertEqual([r["id"] for r in res.data], [self.alice_invoice.id])
        self.assertEqual(self.client.get(reverse("invoice-detail", args=[self.bob_invoice.id])).status_code, 404)
        self.assertEqual(self.client.get(reverse("invoice-student-invoices", args=[self.bob.id])).status_code, 403)
        self.assertEqual([r["id"] for r in self.client.get(reverse("invoice-my-invoices")).data], [self.alice_invoice.id])

    def test_parent_sees_only_their_childs_invoices(self):
        self.client.force_authenticate(user=self.parent)
        self.assertEqual([r["id"] for r in self.client.get(reverse("invoice-list")).data], [self.alice_invoice.id])
        self.assertEqual(self.client.get(reverse("invoice-student-invoices", args=[self.alice.id])).status_code, 200)
        self.assertEqual(self.client.get(reverse("invoice-student-invoices", args=[self.bob.id])).status_code, 403)

    def test_payments_are_scoped_the_same_way(self):
        self.client.force_authenticate(user=self.admin)
        self.pay(self.alice_invoice, "100.00")
        self.pay(self.bob_invoice, "200.00")
        self.client.force_authenticate(user=self.parent)
        self.assertEqual([r["amount"] for r in self.client.get(reverse("payment-list")).data], ["100.00"])

    def test_teachers_have_no_finance_access(self):
        self.client.force_authenticate(user=self.teacher)
        self.assertEqual(self.client.get(reverse("invoice-list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("collection-report")).status_code, 403)

    def test_receipt_pdf_follows_invoice_access(self):
        self.client.force_authenticate(user=self.parent)
        res = self.client.get(reverse("invoice-receipt", args=[self.alice_invoice.id]))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res["Content-Type"], "application/pdf")
        self.assertTrue(res.content.startswith(b"%PDF"))
        self.assertEqual(self.client.get(reverse("invoice-receipt", args=[self.bob_invoice.id])).status_code, 404)


class CollectionReportTests(FinanceTestBase):
    def setUp(self):
        super().setUp()
        self.client.force_authenticate(user=self.admin)
        self.pay(self.alice_invoice, "1000.00")
        self.pay(self.bob_invoice, "250.00")

    def test_summary_totals(self):
        res = self.client.get(reverse("collection-report"), {"fee_structure": self.fee.id})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            {k: Decimal(str(v)) for k, v in res.data["summary"].items()},
            {"total_due": Decimal("2000"), "total_paid": Decimal("1250"), "total_outstanding": Decimal("750")},
        )
        self.assertEqual({r["status"] for r in res.data["rows"]}, {"paid", "partial"})

    def test_csv_export(self):
        res = self.client.get(reverse("collection-report-export"))
        self.assertEqual(res["Content-Type"], "text/csv")
        rows = list(csv.reader(io.StringIO(res.content.decode())))
        self.assertEqual(rows[0], ["Student", "Fee structure", "Amount due", "Amount paid", "Status"])
        self.assertEqual(len(rows), 3)

    def test_not_available_to_students_or_parents(self):
        for user in (self.alice.user, self.parent):
            self.client.force_authenticate(user=user)
            with self.subTest(role=user.role):
                self.assertEqual(self.client.get(reverse("collection-report")).status_code, 403)
                self.assertEqual(self.client.get(reverse("collection-report-export")).status_code, 403)
