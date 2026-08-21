# Vxnald — Manual

Detailed reference for Vxnald: how to use it by role, how it's built, and what's deliberately
left out. See [`README.md`](README.md) for the pitch, stack, and quickstart.

## Demo accounts

`docker compose exec backend python manage.py seed_demo_data` creates two demo schools (Greenwood
High School, Riverside Academy), each fully populated — students, teachers, a parent, an academic
year/class/section, exams and grades, fee structures and invoices, and a branded public website
(logo, theme colors, hero slides, staff, gallery, pages, announcements). Safe to re-run — it skips
anything that already exists. Every seeded account uses the password `password123`.

| Role | Example email |
|---|---|
| Platform admin | `admin@example.com` |
| School admin | `admin@greenwood.edu` |
| Teacher | `teacher1@greenwood.edu` |
| Student | `student1@greenwood.edu` |
| Parent | `parent1@greenwood.edu` |

## Logging in

All roles sign in with email + password. `POST /api/v1/auth/login/` returns an `access`/`refresh`
JWT pair; send `access` as `Authorization: Bearer <token>` on later requests. `GET /api/v1/auth/me/`
returns your own account (id, email, name, role, school). Access tokens expire after 5 minutes —
the frontend refreshes them transparently on a 401, so you shouldn't notice. `/login` redirects to
your role's dashboard on success; `/signup` is the public self-serve school-signup flow (pick a
plan, fill in school + admin details — creates the school and your `school_admin` account together).

## By role

### Platform admin

Lands on `/platform-admin`: school/active/total-student stat tiles, a table of every school (plan,
subscription status, student count, active/suspended). Click a school to reassign its plan or
override its subscription status by hand (a direct DB write, not a Stripe call). **Suspend**/
**Activate** toggles `is_active` — today this only hides the school's public website; it does not
block that school's users from logging in (see Known limitations).

### School admin

Lands on `/school-admin`: counts of students/teachers/classes/enrollments, plus attendance %/grade
average/fee collection % for the current academic year. Everything is scoped to your own school.

- **Students** — add one at a time (name, admission no.; email optional — auto-generated as
  `jane.doe@<subdomain>.vxnald.local` if left blank, deduplicated with a numeric suffix) or bulk
  CSV import (`email,first_name,last_name,admission_no,date_of_birth,gender`; bad rows don't block
  good ones). New accounts get a one-time temporary password shown once.
- **Teachers** — same pattern as students.
- **Classes** — academic years → classes (e.g. "Grade 9") → sections (e.g. "A").
- **Subjects**, **Enrollments** (student → section, teacher → section/subject).
- **Attendance** — per-section report (present days, total days, %), with CSV export.
- **Exams** — must exist before teachers can enter grades against them.
- **Fees** — define a fee structure (school-wide or per-class), generate invoices for every
  actively-enrolled student, record payments inline, CSV-export the collection report, PDF receipt
  per paid/partial invoice.
- **Website** — Branding (logo, primary/secondary theme colors — the primary color becomes an
  accent on the public site's header and buttons); site settings (tagline, contact info, social
  links, banner image); pages; announcements; hero slides; staff directory; photo gallery. All
  content types publish/unpublish independently and can be deleted. A read-only **Messages** table
  shows every public contact-form submission.
- **Billing** — read-only view of plan/status/price/student limit.

### Public website

Every school gets one automatically, live at `/site/<subdomain>` (path-based for now — see Known
limitations), no login needed: hero slider (or a plain tagline banner with no slides published), a
nav built from published pages plus fixed Gallery/Contact links, latest announcements, a staff
grid, a photo gallery page, and a working contact form (a submission is both emailed to the
school's contact address and saved, so it's never lost even if delivery fails).

### Teacher

Lands on `/teacher` (attendance). Pick a section (only ones you're assigned to as homeroom or
subject teacher) and a date; the roster pre-fills from any already-saved record. `/teacher/grades`
works the same way — exam + section + subject you teach, roster with score/remarks. Both are
bulk-save-per-section and idempotent (re-saving a day/exam edits it, doesn't duplicate).

### Student

`/student` — attendance rate + history. `/student/grades` — report card grouped by exam, with a
**Download PDF** button. `/student/fees` — invoices, with a PDF receipt download once paid/partial.

### Parent

`/parent` — same shape as the student views (attendance/report card/fees), for whichever child is
selected via the **Child** dropdown (shown when you have more than one). `/parent/announcements`
shows the school's news. Everything read-only, scoped to your own children. You'll also get an
absence-alert email whenever a child is marked absent, and can request a fee-due reminder run (see
Notifications below). Linking a parent to a student isn't self-serve — a school admin does it via
the backend.

### Notifications

Two kinds of outbound email, both best-effort (a mail failure never blocks the request that
triggered it):

- **Absence alerts** — sent automatically the moment a student is marked absent (single or bulk).
- **Fee-due reminders** — not automatic; run `manage.py send_fee_due_reminders [--days-ahead N]`
  (default 7) by hand or from an external cron. No background scheduler exists yet.

With no `EMAIL_HOST` set, mail goes to the console (`docker compose logs backend`) instead of a
real inbox — enough to verify locally with zero SMTP setup. Set `EMAIL_HOST`/`EMAIL_PORT`/
`EMAIL_HOST_USER`/`EMAIL_HOST_PASSWORD`/`EMAIL_USE_TLS`/`DEFAULT_FROM_EMAIL` in `backend/.env` to
send real email.

### Stripe billing

Works out of the box with zero keys — signup just activates the subscription directly. To go live
in test mode: set `STRIPE_SECRET_KEY`/`STRIPE_PUBLISHABLE_KEY`/`STRIPE_WEBHOOK_SECRET` in
`backend/.env`, run `manage.py sync_stripe_plans` once to create the Stripe Products/Prices, and
point a webhook at `/api/v1/billing/webhook/`.

## Architecture

- **Backend:** Django + DRF, one app per bounded domain (`tenants`, `accounts`, `academics`,
  `attendance`, `assessments`, `finance`, `website`, `billing`, plus a shared `core`). `core`
  holds `TenantScopedModel` (every school-scoped model's base — adds the `school` FK + audit
  timestamps) and `TenantScopedModelViewSet` (auto-filters querysets by the caller's school,
  auto-sets `school` on create) — tenant isolation is enforced centrally, not per-view.
- **Frontend:** Next.js (App Router, TypeScript), Tailwind + shadcn/ui, TanStack Query. Route
  groups: `(auth)` (login/signup), `(dashboard)` (one shell per role), and `site/[slug]` (public
  per-school websites, resolved by subdomain slug in the path).
- **Auth:** JWT (SimpleJWT), email-based login, five roles (`platform_admin`, `school_admin`,
  `teacher`, `student`, `parent`) — every non-platform-admin user belongs to exactly one school.
- **Tenancy:** shared database, `school_id` column on every school-scoped table. Every query is
  scoped both by role permission *and* tenant — verified repeatedly via curl (cross-tenant reads
  return 404, not another school's data) and in the browser throughout the build.
- **Dev environment:** Docker Compose (Postgres + Django + Next.js) from day one — no host-installed
  Postgres or Python/Node toolchain required.

## Known limitations (deliberate, not oversights)

- **Suspend isn't a hard kill switch.** A platform admin's suspend/activate toggle (`School.is_active`)
  only hides the school's public website; a suspended school's users can still log in and use every
  authenticated endpoint. Same for subscription status — login isn't gated on it.
- **Stripe plan changes are direct DB writes.** The platform admin's plan/status override on a
  school's subscription doesn't call Stripe to prorate or update the live subscription.
  `PlatformInvoice` rows are only ever created by the webhook, so there's no billing-history UI
  until a school goes through real Stripe Checkout.
- **Teacher read access to attendance/grades is school-level, not section/subject-level.** Any
  teacher can look up any student's attendance history or report card within their own school —
  *writing* is still locked to sections/subjects they're actually assigned to.
- **Bulk attendance/grade endpoints don't validate enrollment.** `/attendance/bulk/` and
  `/grades/bulk/` trust the caller (admin/teacher UI only) rather than checking the submitted
  student is actually enrolled in the target section.
- **No background task scheduler.** Fee-due reminder emails have to be triggered manually or via
  an external cron (`manage.py send_fee_due_reminders`) — there's no Celery/equivalent in this
  project, added only if a feature actually needs it. Absence alerts, by contrast, fire inline on
  save, so they don't have this problem — but they can re-send if the same day's record is edited
  more than once (no "already notified" tracking).
- **Public website is path-based (`/site/<slug>`), not a real subdomain.** The public API itself is
  already subdomain-agnostic (resolves by slug regardless of how the request arrives) — switching
  to `schoolname.vxnald.com` is a reverse-proxy/DNS/frontend-routing change at deploy time, not an
  application rebuild.
- **No rich text editor.** Page/announcement content is plain text.
- **No refund/reversal flow beyond deleting a `Payment`** (which does correctly recompute the
  invoice's cached `amount_paid`/status).
- **A parent sees one child at a time** via a picker, not a combined multi-child dashboard.
- Vision/Mission/stat-counters/admissions-requirements-style content isn't a dedicated model —
  a school admin writes it into a regular `Page` instead. Deliberate: content that varies per
  school shouldn't need a schema change to customize.

## How it was built

Solo-built, casual pace, no hard deadline, in 8 roadmap phases — foundations & tenancy → people/
academic structure → attendance → grades/report cards → fees/payments → public website → tenant
onboarding & platform billing → dashboards/notifications/parent portal/exports — each phase shipped
something usable end-to-end (verified via curl *and* an actual browser, not just reading the code)
before moving on. A handful of real bugs were caught this way that reading the code alone wouldn't
have surfaced — e.g. a `Select` component silently showing a raw id instead of a label, a viewset
left on the wrong default permission class so a whole dropdown came back empty for teachers, and a
missing `is_published` gate that made every uploaded gallery photo public immediately.

Notable choices along the way: Django/DRF over FastAPI or Spring Boot (batteries-included
auth/admin/ORM, given prior experience); Docker Compose from the very first commit (reproducible
regardless of host machine); tiered flat pricing instead of the market's dominant per-student model
(a competitor-benchmarking finding — per-student pricing is the most common complaint in the
market); the public website bundled with the core system rather than sold separately (a genuine
differentiator — most "serious" competitors don't bundle it); Stripe integration built real but
inert until keys are configured, so local dev and testing never needed live credentials.

Later, a separate single-school reference site was used to gauge what a "full" public website
offers (hero slider, staff directory, photo gallery, working contact form) and that feature set was
reimplemented as per-school, admin-configurable content — not copied — matching this app's existing
CMS pattern rather than hardcoding it per repo the way the reference did.

## Open questions / possible future work

- Multiple academic years / history retention depth — how far back do old records need to stay visible?
- Report card format — letter grades vs. percentages vs. GPA, school-configurable or fixed?
- Custom domain support (`www.actualschool.com`) beyond the platform's own subdomain — later/premium feature.
- SMS notifications alongside email, if a customer actually asks for it.
- Schema-per-tenant or database-per-tenant isolation, if a customer ever needs stronger guarantees
  than the current shared-database-with-`school_id`-column approach.
