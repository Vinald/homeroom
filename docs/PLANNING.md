# Vxnald — Project Plan

See also: [`BENCHMARKING.md`](./BENCHMARKING.md) (competitive research) and [`USER_SCENARIOS.md`](./USER_SCENARIOS.md) (persona scenarios) — both fed into the roadmap and open decisions below. The pre-implementation `TECHNICAL_DESIGN.md` (project structure/schema/endpoints as originally planned before Phase 0) was removed once it drifted out of sync with the real, built system — the actual code plus `BUILD_LOG.md` and the `PHASE*_CHECKLIST.md` files are the authoritative record of what got built.

## 1. Overview

- **Name:** Vxnald.
- **Scope:** Multi-tenant SaaS — one platform serving many schools as customers, each school's data isolated from the others. Each school also gets a public-facing school website as part of the package.
- **Builder:** Solo, casual pace — no hard deadline.
- **MVP goal:** Students, classes & attendance + grades/report cards + fees/payments, all in v1, scoped per-school.
- **Stack:**
  - **Backend:** Django + Django REST Framework, PostgreSQL.
    - Why: this is CRUD/admin-heavy work (student records, grades, fees) — Django's built-in admin, ORM, and auth save a lot of hand-rolled plumbing, and it's proven at production scale. Chosen over FastAPI (less batteries-included for auth/admin) and Spring Boot (slower dev velocity for a solo builder), given prior experience with Django.
  - **Frontend:** Next.js (TypeScript, App Router), Tailwind + shadcn/ui, TanStack Query for data fetching against the Django API.
    - Why: role-based portals (admin/teacher/student/parent) via routing, and it can also host each school's public marketing/website pages — one framework for both the app and the public site.
  - **Deployment:** Vercel (frontend), a managed Postgres + app host for the Django backend (e.g. Railway/Render — decide when we get there).

## 2. Project structure (planned)

Monorepo — one repo holding both backend and frontend, since this is a solo effort and they evolve together. Nothing here is scaffolded yet; this is the intended layout for when Phase 0 starts.

```
school-magament-system/
├── backend/                     # Django + DRF
│   ├── config/                  # settings, root urls, wsgi/asgi
│   ├── apps/
│   │   ├── tenants/              # school (tenant) model, tenant-scoping middleware/mixins
│   │   ├── accounts/             # users, auth, roles/permissions
│   │   ├── academics/            # classes, sections, subjects, enrollment
│   │   ├── attendance/
│   │   ├── assessments/          # exams, grades, report cards
│   │   ├── finance/               # school-internal fee structures, invoices, payments
│   │   ├── website/                # per-school public site content (pages, announcements, media)
│   │   └── billing/                 # platform-level subscriptions/billing
│   ├── manage.py
│   └── pyproject.toml (or requirements/)
├── frontend/                     # Next.js
│   ├── app/
│   │   ├── (marketing)/           # public marketing/pricing pages for the SaaS product itself
│   │   ├── (school-site)/          # each school's public website, resolved by subdomain
│   │   ├── (dashboard)/
│   │   │   ├── admin/               # school admin portal
│   │   │   ├── teacher/
│   │   │   └── student/
│   │   └── (auth)/                 # login/signup
│   ├── components/
│   ├── lib/                        # API client, auth helpers, hooks
│   └── package.json
├── docs/
│   └── PLANNING.md
└── .claude/
    └── skills/school-mgmt-plan/
```

Notes:
- `apps/tenants` is the foundation everything else depends on — every other Django app's models get a `school` FK, and a shared base queryset/permission class enforces tenant scoping so individual views can't forget it.
- `(marketing)`, `(school-site)`, `(dashboard)`, `(auth)` are Next.js route groups — they share one deployable app but keep concerns visually separated in the codebase.
- Backend and frontend stay decoupled (REST API boundary) so either could later be redeployed or swapped independently if needed.

## 3. Roles & access

| Role | Can do |
|---|---|
| Platform admin *(you)* | Manage tenant (school) accounts, subscriptions, platform-wide settings |
| School admin | Full CRUD on students, teachers, classes, fees, website content — scoped to their school |
| Teacher | Manage attendance & grades for their assigned classes; view their students |
| Student | View own attendance, grades, report card, fee status |
| Parent *(later phase, optional)* | View their child's attendance, grades, fee status |

Every school-scoped model carries a `school_id` (tenant) foreign key, and access control must enforce **both** role permissions **and** tenant isolation — a school admin or teacher must never be able to see another school's data, enforced at the query layer (not just hidden in the UI).

## 4. Core domain model (conceptual, not schema yet)

- **Tenancy:** schools (tenant), subscription/plan info per school
- **People:** users (auth identity), profiles (platform admin/school admin/teacher/student/parent), students, teachers — all scoped to a school except platform admin
- **Academic structure:** academic_years, classes (e.g. "Grade 9"), sections (e.g. "9-A"), subjects, class_subject_teacher assignments
- **Enrollment:** which student is in which class/section for which academic year
- **Attendance:** daily attendance records per student per class session
- **Assessment:** exams/assessments, grade entries per student per subject per exam, computed report cards
- **Finance (school-internal):** fee_structures (per class/term), invoices per student, payments against invoices
- **School website:** per-school site settings (name, logo, theme/colors, domain/subdomain), pages (home/about/admissions/contact), announcements/news posts, media/gallery
- **Billing (platform-level):** subscription plans, per-school billing status — separate from the school-internal fees module above

## 5. Roadmap (phased milestones)

Sizes are rough relative effort (S/M/L), not calendar time — useful for pacing a solo, no-deadline build.

### Phase 0 — Foundations `L`
- Django + DRF backend scaffold, Next.js frontend scaffold, repo structure, env config
- Core tenancy model: school as a first-class entity, every school-scoped table carries `school_id`
- Auth: platform admin / school admin / teacher / student login
- Base layout, role-based routing/dashboards (empty shells)

### Phase 1 — People & academic structure `M`
- School admin CRUD: students, teachers, classes, sections, subjects
- Enrollment: assign students to class/section per academic year
- Assign teachers to subjects/classes

### Phase 2 — Attendance `S`
- Teacher: take daily attendance for their class
- Student: view own attendance history
- School admin: view/edit attendance, basic attendance reports (e.g. % present)

### Phase 3 — Grades & report cards `M`
- Define exams/assessments per term
- Teacher: enter grades per student/subject/exam
- Generate report card view per student (and printable/exportable version)

### Phase 4 — Fees & payments `M`
- Define fee structures per class/term
- Generate invoices per student
- Record payments, track outstanding balance
- School admin: fee collection reports

### Phase 5 — Public school website `M`
- Per-school site settings: name, logo, theme colors, subdomain (e.g. `schoolname.yourapp.com`)
- Editable pages: home, about, admissions/contact
- Announcements/news feed, media/photo gallery
- This is a sales differentiator — revisit whether to pull it earlier once Phase 0's tenancy model exists

### Phase 6 — Tenant onboarding & platform billing `M`
- Self-serve (or admin-assisted) school signup flow
- Subscription plans, payment integration (e.g. Stripe) for platform billing — distinct from the school's own fee-collection module in Phase 4
- Plan limits/tiers if applicable (e.g. student count caps per tier)

### Phase 7 — Polish & extras `L`
- Dashboards with real summaries (attendance %, fee collection, grade averages)
- Notifications (e.g. absence alerts, fee due reminders) — email to start
- Parent portal (read-only view of their child's data)
- Data export (CSV/PDF report cards, fee receipts)

Each phase should end with something usable end-to-end (not just backend) — e.g. after Phase 2 you can actually run attendance for a real class, not just have the tables for it. Dependency order: 0 → 1 → 2/3/4 (can interleave once 1 is done) → 5 → 6 → 7. Phase 5 (website) only needs Phase 0's tenancy model, so it's the one phase most reasonable to pull earlier if you want a sellable demo sooner.

## 6. Non-functional considerations

- **Tenant isolation:** every query scoped to `school_id`; consider a shared-DB-with-tenant-column approach for MVP (see open decisions) but enforce isolation centrally (e.g. DRF permission/queryset base classes), not per-view
- **Data integrity:** one academic year/class/section per student per term — avoid double-enrollment
- **Auditability:** who edited attendance/grades and when (simple updated_by/updated_at is enough for v1)
- **Backups:** managed Postgres backups; confirm retention on whatever host is chosen
- **Privacy:** student data is sensitive — restrict admin-only fields (e.g. contact info) at the API/query layer, not just UI hiding

## 7. Open decisions to revisit later

- **Multi-tenancy approach:** shared database with a `school_id` column on every table (simpler, cheaper, recommended for MVP) vs. schema-per-tenant or database-per-tenant (stronger isolation, more ops overhead) — start shared, revisit if a customer needs stronger isolation guarantees.
- **Domains:** partially resolved in Phase 5 — the public website API is already subdomain-agnostic (resolves by `school_slug` regardless of how the request arrives), but the frontend currently serves it path-based (`/site/{slug}`) rather than via a real subdomain, since `schoolname.vxnald.com` routing needs a reverse proxy/wildcard DNS at deploy time. Switching later is a routing change only, not a rebuild. Custom domain support (`www.actualschool.com`) still a later/premium feature.
- **Website customization depth:** fixed template with configurable content/branding shipped in Phase 5 (logo/colors come from `School`, tagline/contact/social from `SiteSettings`, content from `Page`) — a full drag-and-drop site builder remains out of scope, as recommended here originally.
- ~~**Pricing model**~~ — resolved in Phase 6: tiered flat plans (Starter/Growth/Enterprise, each a flat monthly price with a student-count cap), not per-student pricing — matches the differentiator flagged in `BENCHMARKING.md` (per-student pricing is the market's top complaint).
- Multiple academic years/history retention — how far back do we need old records visible?
- ~~**Notification channel**~~ — resolved in Phase 7 for now: email only (`apps.core.notifications`, console backend in dev, real SMTP via env vars). SMS remains a possible later addition if a customer needs it, but wasn't built — no cost/complexity taken on for a channel nothing has asked for yet.
- Report card format/template — school-specific grading scale (letter grades vs percentages vs GPA)?
- ~~**Parent portal timing**~~ — resolved: stayed in Phase 7 rather than pulling earlier (built in normal roadmap order once Phases 1–4 gave it real student data to attach to) — see `PHASE7_CHECKLIST.md`.
- ~~**CSV roster import**~~ — resolved: landed in Phase 1 as `POST /api/v1/students/import/` (see `BUILD_LOG.md`, `USER_MANUAL.md`).
- ~~**Student fee visibility**~~ — resolved in Phase 4: students see their own invoices read-only (`GET /invoices/me/`, `/student/fees`), same pattern as attendance/grades.

## 8. Next step

Phases 0–7 (foundations, people & academic structure, attendance, grades & report cards, fees & payments, public school website, tenant onboarding & platform billing, and dashboards/notifications/parent portal/exports) are all built and verified end-to-end — see `PHASE0_CHECKLIST.md` through `PHASE7_CHECKLIST.md`. That's the full roadmap in section 5 — remaining work is refinement/polish (e.g. closing the known gaps noted in each phase's checklist) rather than a new phase, unless new scope gets added to the roadmap.
