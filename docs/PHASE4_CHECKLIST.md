# Vxnald — Phase 4 Build Checklist

Fees & payments, per `PLANNING.md`'s roadmap. Builds on Phase 0–3.

## Backend

- [x] `finance` app scaffolded, added to `INSTALLED_APPS`
- [x] `FeeStructure` (tenant-scoped; `school_class` nullable — blank means school-wide), `Invoice` (tenant-scoped, unique per student+fee-structure, `amount_paid`/`status` are server-computed, not client-settable), `Payment` (tenant-scoped)
- [x] `FinancePermission` — admins full access scoped to school; students read-only, own invoices/payments only; no teacher access (no scenario needs it)
- [x] `FeeStructureViewSet` is admin-only (`IsSchoolAdminOrPlatformAdmin`) — no read-only broadening needed here, unlike `Exam`/`Subject` in Phase 3, since nothing else reads it directly (students see their own invoice, not the raw fee structure)
- [x] `POST /invoices/generate/` — bulk-creates one invoice per actively-enrolled student a fee structure applies to (via `Enrollment`, scoped to the fee structure's class if set, else school-wide), idempotent via `get_or_create`
- [x] Recording a `Payment` recomputes its `Invoice.amount_paid` (sum of payments) and `status` (unpaid/partial/paid) server-side; same on payment edit/delete. A payment that would exceed the invoice's `amount_due` is rejected.
- [x] `GET /finance/reports/collection/?fee_structure=<id>` — per-student due/paid/status rows plus due/paid/outstanding totals
- [x] `GET /invoices/me/` (student) and `GET /invoices/student/{id}/` (admin) — same "me" + "student/{id}" pattern as attendance/assessments
- [x] Migrations created and run
- [x] Verified end-to-end via curl: fee structure creation, invoice generation (and idempotency — re-running creates zero new invoices), partial payment → status becomes `partial`, completing payment → status becomes `paid`, overpayment correctly rejected (400), collection report totals correct, student sees only their own invoice via both `/invoices/me/` and the generic list, student blocked from recording payments (403), teacher has no finance access at all (403)

## Frontend

- [x] `/school-admin/fees` — add a fee structure, list fee structures with a "Generate invoices" button per row, collection report (pick a fee structure, see per-student due/paid/status with an inline payment-recording form for anything not yet fully paid)
- [x] `/student/fees` — own invoices: amount due, amount paid, status, due date
- [x] Nav updated for school_admin and student
- [x] **Verified end-to-end in the browser** (using JS-driven clicks — see Phase 3's lesson about checking real interaction reliability): selected a fee structure in the collection report, recorded a partial payment for a student via the inline form, confirmed the report updated live (status → "partial", summary totals updated), then confirmed as that student their own `/student/fees` page showed the identical updated numbers.

## Notes / simplifications

- `amount_paid`/`status` on `Invoice` are a cached aggregate recomputed on every payment write, not queried live on every read — matches the same "computed but not always live-aggregated" trade-off already made for report cards, just cached this time since payments are written far less often than they're read.
- No partial refund / payment reversal flow beyond deleting a `Payment` (which does recompute the invoice correctly) — good enough for MVP, revisit if refunds turn out to need their own audit trail.
- `FeeStructureViewSet` deliberately stayed admin-only rather than getting the `SchoolStaffReadOnlyOrAdminWrite` treatment `Exam`/`Subject` got in Phase 3 — there's no current scenario where a teacher or student needs to browse raw fee structure definitions directly.
