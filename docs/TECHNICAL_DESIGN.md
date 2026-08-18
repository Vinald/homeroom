# Vxnald — Technical Design (Structure, Schema, Apps, Endpoints)

Still planning — no code yet. This is the detailed design that Phase 0 scaffolding will follow, building on the stack/roadmap in [`PLANNING.md`](./PLANNING.md) and the roles/scenarios in [`USER_SCENARIOS.md`](./USER_SCENARIOS.md).

## 1. Project structure (detailed)

```
school-magament-system/
├── backend/
│   ├── config/
│   │   ├── settings/            # base.py, dev.py, prod.py
│   │   ├── urls.py               # root router: /api/v1/... per app
│   │   └── wsgi.py / asgi.py
│   ├── apps/
│   │   ├── core/                 # TenantScopedModel base, audit mixin, shared permissions
│   │   ├── tenants/               # School model, tenant-scoping middleware
│   │   ├── accounts/               # User, profiles, auth
│   │   ├── academics/               # AcademicYear, SchoolClass, Section, Subject, Enrollment
│   │   ├── attendance/
│   │   ├── assessments/              # Exam, Grade, ReportCard
│   │   ├── finance/                   # FeeStructure, Invoice, Payment (school-internal)
│   │   ├── website/                    # SiteSettings, Page, Announcement, MediaItem
│   │   └── billing/                     # Plan, Subscription, PlatformInvoice (platform-level)
│   │   # each app: models.py, serializers.py, views.py, urls.py, permissions.py, admin.py
│   ├── manage.py
│   └── pyproject.toml
├── frontend/
│   ├── app/
│   │   ├── (marketing)/            # our own SaaS pricing/marketing pages
│   │   ├── (school-site)/           # public per-school website, resolved by subdomain
│   │   ├── (dashboard)/
│   │   │   ├── platform-admin/
│   │   │   ├── school-admin/
│   │   │   ├── teacher/
│   │   │   ├── student/
│   │   │   └── parent/
│   │   └── (auth)/
│   ├── components/
│   ├── lib/                        # api-client.ts, auth helpers, hooks
│   └── package.json
└── docs/
```

Each Django app owns one bounded slice of the domain and stays independently testable; `core` holds the tenant-scoping base class every other app's models inherit from, so isolation is enforced in one place rather than per-view.

## 2. Database schema (conceptual)

Every table below carries a `school` FK (tenant) unless marked platform-level. Timestamps (`created_at`/`updated_at`) are on all tables via `AuditModel`, omitted below for brevity. Deletes are hard deletes for now (MVP simplicity) — revisit if losing academic records to an accidental delete turns out to matter in practice.

### `tenants`
- **School** — `name`, `subdomain` (unique), `custom_domain` (nullable), `logo`, `theme_primary_color`, `theme_secondary_color`, `is_active`

### `accounts`
- **User** — `email` (unique), `password`, `role` (platform_admin / school_admin / teacher / student / parent), `school` (nullable — null only for platform_admin), `is_active`
- **TeacherProfile** — `user` (1:1), `phone`, `hire_date`
- **StudentProfile** — `user` (1:1), `admission_no`, `date_of_birth`, `gender`, `enrollment_date`
- **ParentProfile** — `user` (1:1), `phone`
- **ParentStudentLink** — `parent`, `student` (many-to-many — a parent can have multiple children; a student can have multiple guardians)

### `academics`
- **AcademicYear** — `name` (e.g. "2026/2027"), `start_date`, `end_date`, `is_current`
- **SchoolClass** — `academic_year`, `name` (e.g. "Grade 9")
- **Section** — `school_class`, `name` (e.g. "A"), `homeroom_teacher` (nullable)
- **Subject** — `name`, `code`
- **ClassSubjectTeacher** — `section`, `subject`, `teacher`
- **Enrollment** — `student`, `section`, `academic_year`, `enrolled_on`, `status` (active/transferred/graduated)

### `attendance`
- **AttendanceRecord** — `student`, `section`, `date`, `status` (present/absent/late/excused), `marked_by` (teacher), `remarks` — unique on (`student`, `date`)
  - Per-period attendance (rather than one record per day) is a possible later refinement, not MVP.

### `assessments`
- **Exam** — `academic_year`, `name`, `term`, `start_date`, `end_date`
- **Grade** — `exam`, `student`, `subject`, `score`, `max_score`, `remarks`, `entered_by` (teacher)
- **ReportCard** — computed on demand from `Grade` + `AttendanceRecord` for a student/term rather than stored, unless PDF caching turns out to be needed for performance.

### `finance` (school-internal fee collection)
- **FeeStructure** — `academic_year`, `school_class` (nullable — school-wide or per-class), `name`, `amount`, `due_date`, `term`
- **Invoice** — `student`, `fee_structure`, `amount_due`, `amount_paid`, `status` (unpaid/partial/paid), `due_date`
- **Payment** — `invoice`, `amount`, `paid_on`, `method` (cash/bank/mobile_money/card), `reference_no`, `recorded_by`

### `website` (public per-school site content)
- **SiteSettings** — `school` (1:1), `tagline`, `banner_image`, `contact_email`, `contact_phone`, `address`, `social_links` (JSON)
- **Page** — `slug`, `title`, `content` (richtext/markdown), `is_published`, `order`
- **Announcement** — `title`, `body`, `published_at`, `is_published`
- **MediaItem** — `image`, `caption`, `gallery_category`

### `billing` (platform-level — not tied to a `school_id` the same way; each row belongs to exactly one school as the *customer*, but this is our revenue, not the school's)
- **Plan** — `name`, `price`, `billing_interval`, `student_limit` (nullable), `features` (JSON)
- **Subscription** — `school` (1:1), `plan`, `status` (trialing/active/past_due/cancelled), `current_period_end`, `stripe_customer_id`, `stripe_subscription_id`
- **PlatformInvoice** — `subscription`, `amount`, `status`, `issued_at`, `paid_at` — deliberately named distinctly from `finance.Invoice` (a school's invoice to *its* students) to avoid confusion between the two billing relationships in this system.

## 3. Django apps needed

| App | Responsibility |
|---|---|
| `core` | Shared base classes: tenant-scoped queryset/model, audit mixin, common permissions |
| `tenants` | School (tenant) model, tenant resolution (subdomain → school) |
| `accounts` | Custom User model, role-based profiles, auth (login/logout/token refresh) |
| `academics` | Academic years, classes, sections, subjects, teacher assignments, enrollment |
| `attendance` | Daily attendance records and reporting |
| `assessments` | Exams, grades, report card generation |
| `finance` | School-internal fee structures, invoices, payments |
| `website` | Per-school public site settings, pages, announcements, media |
| `billing` | Platform-level subscription plans and billing (Phase 6) |

Build order follows the roadmap phases in `PLANNING.md`: `core`/`tenants`/`accounts` first (Phase 0), then `academics` (Phase 1), `attendance` (Phase 2), `assessments` (Phase 3), `finance` (Phase 4), `website` (Phase 5), `billing` (Phase 6).

## 4. API endpoints needed

All under `/api/v1/`. Auth via JWT (access + refresh); every non-public endpoint requires both an authenticated user *and* passes tenant-scoping (a school_admin/teacher/student token can only ever touch rows where `school == request.user.school`).

### Auth (`accounts`)
- `POST /auth/login/`
- `POST /auth/logout/`
- `POST /auth/token/refresh/`
- `GET /auth/me/` — current user + role + school

### Platform admin (`tenants`, `billing`) — platform_admin role only
- `GET/POST /schools/`
- `GET/PATCH/DELETE /schools/{id}/`
- `POST /schools/{id}/suspend/`
- `POST /schools/{id}/activate/`
- `GET /plans/`
- `GET/POST /schools/{id}/subscription/`

### People & academics (`accounts`, `academics`) — school_admin
- `GET/POST /students/`, `GET/PATCH/DELETE /students/{id}/` — `email` is optional; if omitted it's auto-generated from the name (`first.last@<school-subdomain>.vxnald.local`, deduplicated with a numeric suffix on collision). Creating one returns a one-time `temporary_password`.
- `POST /students/import/` — CSV roster import (resolved from `PLANNING.md`'s open decisions; landed in Phase 1). Same auto-email behavior on a blank `email` column.
- `GET/POST /teachers/`, `GET/PATCH/DELETE /teachers/{id}/` — same auto-email/temp-password behavior as students.
- `GET/POST /classes/`, `GET/POST /classes/{id}/sections/`
- `GET/POST /subjects/` — admin-write, admin+teacher read (`SchoolStaffReadOnlyOrAdminWrite`, added in Phase 3 once the teacher grade-entry flow needed to read the subject list)
- `POST /sections/{id}/assign-teacher/`
- `GET/POST /enrollments/`

### Attendance
- `GET/POST /attendance/`, `GET/PATCH/DELETE /attendance/{id}/` — filter list by `?section=` + `?date=`
- `POST /attendance/bulk/` — teacher submits a whole section's attendance in one call (upserts per student+date)
- `GET /attendance/me/` — the current student's own history (no id needed)
- `GET /attendance/student/{id}/` — a specific student's history, for a teacher/admin
- `GET /attendance/reports/section/{id}/` — per-student attendance % for a section, for a school admin/teacher
- "My sections" / roster for the attendance-taking form: see the shared `GET /my-sections/` and `GET /sections/{id}/roster/` endpoints under Assessments below — moved out of `attendance` in Phase 3 once `assessments` needed the identical logic.
- Access: platform/school admins — full access, scoped to their school. Teachers — read/write, but only for sections they're assigned to (homeroom or subject). Students — read-only, own records only.

### Assessments
- `GET/POST /exams/`, `GET/PATCH/DELETE /exams/{id}/` — admin-write, admin+teacher read (`SchoolStaffReadOnlyOrAdminWrite`)
- `GET/POST /grades/`, `GET/PATCH/DELETE /grades/{id}/` — filter list by `?exam=` + `?subject=`
- `POST /grades/bulk/` — teacher submits grades for a whole section's subject on one exam at once (upserts per exam+student+subject)
- `GET /report-cards/me/` — the current student's own report card
- `GET /report-cards/student/{id}/?academic_year=<id>` — a specific student's report card (teacher/admin), grades grouped by exam plus an attendance summary computed on demand from `attendance.AttendanceRecord`
- Access: same shape as attendance — admins full access scoped to school; teachers read/write grades only for subjects they teach (`ClassSubjectTeacher`); students read-only, own grades/report card only.

**Shared teaching-assignment endpoints** (moved to `academics` during Phase 3, since both attendance and assessments needed the identical logic — reused rather than duplicated a second time):
- `GET /my-sections/` — sections the current user can act on (a teacher's own assignments; every section in the school for admins)
- `GET /sections/{id}/roster/` — enrolled students for a section
- Backed by `apps.academics.services.teacher_section_ids()` / `section_roster()`; `apps.attendance` imports these rather than keeping its own copy.

### Finance (school-internal)
- `GET/POST /fee-structures/`, `GET/PATCH/DELETE /fee-structures/{id}/` — admin-only (`IsSchoolAdminOrPlatformAdmin`); `school_class` is nullable (blank = school-wide)
- `GET/POST /invoices/`, `GET/PATCH/DELETE /invoices/{id}/` — filter list by `?fee_structure=`
- `POST /invoices/generate/` — `{"fee_structure": <id>}`, creates one invoice per actively-enrolled student the fee structure applies to (idempotent — re-running only creates the missing ones, via `get_or_create`)
- `GET /invoices/me/` — the current student's own invoices
- `GET /invoices/student/{id}/` — a specific student's invoices, for an admin
- `GET/POST /payments/`, `GET/PATCH/DELETE /payments/{id}/` — filter list by `?invoice=`. Recording, editing, or deleting a payment recomputes its invoice's `amount_paid`/`status` server-side (`Invoice.amount_paid` is a cached aggregate, not user-settable). A payment that would push `amount_paid` past `amount_due` is rejected (400).
- `GET /finance/reports/collection/?fee_structure=<id>` — per-student due/paid/status rows plus totals, for a school admin
- Access (`FinancePermission`): admins full access, scoped to their school. Students read-only, own invoices/payments only. No teacher access — no scenario in `USER_SCENARIOS.md` needs it.

### Website — authenticated (school_admin manages own site; `IsSchoolAdminOrPlatformAdmin`)
- `GET/PATCH /website/settings/` — one row per school, created automatically on first access (no explicit create step)
- `GET/POST/PATCH/DELETE /website/pages/`
- `GET/POST/PATCH/DELETE /website/announcements/`
- `GET/POST/PATCH/DELETE /website/media/`

### Website — public (unauthenticated, `AllowAny`, resolved by school subdomain in the URL path)
- `GET /public/{school_slug}/site/` — school identity (name, logo, theme colors) + site settings, 404 if the school doesn't exist or is inactive
- `GET /public/{school_slug}/pages/` — published pages only, for building site nav
- `GET /public/{school_slug}/pages/{slug}/` — one published page's content, 404 if unpublished or missing
- `GET /public/{school_slug}/announcements/` — published announcements only
- `GET /public/{school_slug}/media/` — the school's media/gallery items
- Frontend note: real subdomain routing (`schoolname.vxnald.com`) is a deployment-time reverse-proxy/DNS concern (see `PLANNING.md`'s open decisions) — for now the frontend serves the public site path-based at `/site/{school_slug}` and `/site/{school_slug}/{page_slug}`, hitting the same subdomain-agnostic public API. Switching to real subdomains later only touches routing, not this API.

## 5. Open questions carried from this design

- Report card: generate on demand vs. store/cache a PDF — leaning "generate on demand" until performance says otherwise.
- CSV import (`/students/import/`) needs a defined column format and a validation/preview step before commit — not designed yet.
- Bulk attendance/grade endpoints (`/attendance/bulk/`, `/grades/bulk/`) are assumed from the teacher scenarios in `USER_SCENARIOS.md` (fast, whole-class entry) rather than one row at a time — confirm this matches intent before building.
