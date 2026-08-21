# Vxnald — Phase 7 Build Checklist

Polish & extras, per `PLANNING.md`'s roadmap: dashboards with real summaries, notifications, parent portal, data export. The last roadmap phase.

## Parent portal

- [x] `ParentProfile`/`children` M2M already existed since Phase 0 (unused until now) — no schema change needed
- [x] `GET /api/v1/parents/me/children/` (`accounts.views.MyChildrenView`) — the authenticated parent's own children, reusing `StudentSerializer`
- [x] `apps.accounts.utils.is_parent_of(user, student)` — shared ownership check, used by attendance/assessments/finance
- [x] Parents added as a read-only role (`SAFE_METHODS` only) to `AttendancePermission`, `GradePermission`, `FinancePermission`
- [x] Reused the existing `student/{id}` endpoints instead of adding parent-specific ones: `GET /attendance/student/{id}/`, `GET /report-cards/student/{id}/`, `GET /invoices/student/{id}/` — each now checks `is_parent_of` for the `PARENT` role, and list `get_queryset`s (`AttendanceViewSet`, `GradeViewSet`, `InvoiceViewSet`, `PaymentViewSet`) filter to the parent's own children
- [x] Staff-only aggregate reports (`attendance/reports/section/{id}/`, `finance/reports/collection/`) explicitly block `PARENT` (previously only blocked `STUDENT`) — a parent's own-child scoping doesn't apply to a whole-section/whole-school report
- [x] Announcements: no new backend endpoint — parent frontend calls the existing public `GET /public/{school_slug}/announcements/` using the parent's own `school_subdomain` (from `/auth/me/`), same subdomain-agnostic public API the school website already uses
- [x] `/parent` (attendance), `/parent/grades` (report card), `/parent/fees` (invoices), `/parent/announcements` — each with a `ChildSelect` picker (`components/child-select.tsx`) when a parent has more than one child; picker resets to the first child per-page rather than persisting across pages, matching this codebase's existing self-contained-page style
- [x] `parent` added to the dashboard nav (`app/(dashboard)/layout.tsx`) — previously routed to an empty shell with no nav at all
- [x] Verified via curl: parent can read their own children's attendance/report-card/invoices; blocked (403) from a same-school non-child student, blocked from writes, blocked from staff-only reports; list endpoints correctly scoped to only the parent's children
- [x] Verified in the browser: logged in as `parent1@greenwood.edu` (3 children), switched children on the attendance tab and confirmed different real data loaded per child, checked report card/fees/announcements tabs
- [x] Found and fixed a pre-existing, unrelated data issue while testing: the seeded Greenwood/Riverside schools had `is_active=False` (left over from earlier Stripe-era suspend/activate testing), which 404'd the public announcements endpoint — reactivated both for local dev
- [x] Found and fixed a real frontend bug: the announcements page rendered fully blank (no loading text, no empty-state message) if the query errored, since `isLoading` is `false` once an error settles and the JSX had no `isError` branch — added one

## Dashboards

- [x] `GET /api/v1/dashboard/summary/` (`apps.core.views.DashboardSummaryView`, new `apps/core/urls.py`) — school-wide attendance %, grade average, and fee collection (`total_due`/`total_paid`/`total_outstanding`/`collection_percent`) for the school admin's own school, or `?school=<id>` for the platform admin; `IsSchoolAdminOrPlatformAdmin`-gated, same as every other admin-only aggregate
- [x] Scoped to the `AcademicYear` marked `is_current=True` where one exists (falls back to all records otherwise) — attendance via `section__school_class__academic_year__is_current`, grades via `exam__academic_year__is_current`; fee totals are all-time, matching `CollectionReportView`'s existing (also unscoped) behavior
- [x] `/school-admin` overview page gained a second stat-card row (Attendance / Grade average / Fee collection %) alongside the existing Students/Teachers/Classes/Enrollments counts — `lib/api/dashboard.ts` added
- [x] Deliberately did not build a platform-admin or teacher-facing dashboard beyond what already existed — the roadmap line and `USER_SCENARIOS.md` both frame "dashboard with real summaries" as a school-admin feature; the platform admin already has its schools table from Phase 6
- [x] Verified via curl (school admin, platform admin with/without `?school=`, student correctly 403'd) and in the browser (numbers match the curl output exactly)

## Notifications

- [x] Email settings added to `config/settings/base.py`, same "inert until configured" pattern as Stripe: `EMAIL_HOST` blank → console backend (mail lands in `docker compose logs backend`, no real SMTP needed for local dev/verification); set `EMAIL_HOST` (+ port/user/password/TLS) → real SMTP backend. `DEFAULT_FROM_EMAIL` also added. Documented in `.env.example`.
- [x] `apps/core/notifications.py` — `notify_absence(record)` and `notify_fee_due(invoice)`, both looking up parent emails via `student.parents.values_list("user__email")` and sending with `fail_silently=True` so a mail failure can never break the attendance/payment request it's attached to
- [x] `notify_absence` wired into both places an `AttendanceRecord` gets saved with a status: `AttendanceViewSet.perform_create` and the `bulk` action (fires once per record in the batch, after the transaction commits)
- [x] `manage.py send_fee_due_reminders [--days-ahead N]` (new command, `apps/finance/management/commands/`) — emails every parent of a student with an unpaid/partial invoice due within N days (default 7) or already overdue; meant to be run manually or wired to a daily cron later — there's no background task runner (Celery etc.) in this project, so a management command is the pragmatic stopgap, same spirit as `sync_stripe_plans`
- [x] No frontend changes — notifications are purely server-side email, nothing to render
- [x] Verified: marked a student absent via `/attendance/bulk/` as a teacher and confirmed the parent-addressed email appeared in the backend container's console log with the right subject/body; ran `send_fee_due_reminders --days-ahead 60` and confirmed reminder emails for both outstanding demo invoices

## Data export

- [x] Added `reportlab` as a backend dependency (chosen over `weasyprint`/`xhtml2pdf` — pure-Python-installable, no extra system packages needed in the Docker image)
- [x] `GET /report-cards/me/export/` and `GET /report-cards/student/{id}/export/` — PDF version of the existing report card endpoints, built with `reportlab.platypus`; refactored the shared ownership check out into `_check_report_card_access()` first so the JSON and PDF views can't drift apart
- [x] `GET /invoices/{id}/receipt/` — PDF fee receipt (invoice details + every payment recorded against it), added as a detail `@action` on `InvoiceViewSet` — access control is free: `get_object()` is already scoped by the viewset's `get_queryset()` (admin/own-student/own-child-parent), so a student or parent hitting another family's invoice id gets a 404, no new permission logic needed
- [x] `GET /attendance/reports/section/{id}/export/` and `GET /finance/reports/collection/export/?fee_structure=<id>` — CSV versions of the existing section/collection reports; refactored each into a shared row-building helper (`_section_report_rows`, `_collection_report_invoices`) reused by both the JSON and CSV views
- [x] Frontend: `downloadFile(path, filename)` added to `lib/api-client.ts` — plain `<a href>` can't carry the `Authorization` header, so this fetches the file as a blob (with the same 401-refresh-and-retry logic as every other request) and triggers the save via a throwaway anchor element
- [x] "Download PDF" on `/student/grades` and `/parent/grades`; a "Download" receipt button per paid/partial invoice row on `/student/fees`, `/parent/fees`, and the admin collection report table; "Export CSV" on `/school-admin/attendance` and the admin collection report
- [x] Verified via curl: report card PDF (student self, parent-of-child, blocked for a non-child), invoice receipt PDF (owner, 404 for a non-owned invoice), both CSV exports, all producing valid files with the right content-type
- [x] Verified in the browser end to end: clicked every new download/export button as the relevant role and confirmed (via the network panel) each request actually hit its export endpoint and returned 200

## Notes / simplifications

- A parent sees their own children's data one at a time via a picker, not a combined multi-child view — matches the scenario in `USER_SCENARIOS.md` ("see my child's attendance/grades/fee balance") without building a more complex aggregate-across-children UI that wasn't asked for.
- Absence notifications can re-send on every re-save of the same day's record (e.g. a teacher editing a status back to absent after correcting it) rather than tracking "already notified" — acceptable for MVP, same category of simplification as other known gaps in this project (e.g. Phase 6's non-prorated plan changes).
- No background task scheduler exists yet, so `send_fee_due_reminders` has to be run by hand (or an external cron) rather than firing automatically — matches this being a solo, casual-pace build with no infrastructure added before it's actually needed.
